from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from datetime import datetime, date
import os
import uuid
from src.models.user import db
from src.models.booking import Customer, Booking, BookingPhoto, GalleryPhoto

booking_bp = Blueprint('booking', __name__)

# Service pricing configuration
SERVICE_PRICING = {
    'lawn-care': {'base_price': 80, 'name': 'Lawn Care & Garden Maintenance'},
    'window-cleaning': {'base_price': 120, 'name': 'Professional Window Cleaning'},
    'car-wash': {'base_price': 60, 'name': 'Mobile Car Wash & Detailing'}
}

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@booking_bp.route('/bookings', methods=['POST'])
def create_booking():
    """Create a new booking"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['customer', 'service', 'location', 'datetime']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        customer_data = data['customer']
        service_data = data['service']
        location_data = data['location']
        datetime_data = data['datetime']
        
        # Check if customer exists or create new one
        customer = Customer.query.filter_by(email=customer_data['email']).first()
        if not customer:
            customer = Customer(
                first_name=customer_data['firstName'],
                last_name=customer_data['lastName'],
                phone=customer_data['phone'],
                email=customer_data['email']
            )
            db.session.add(customer)
            db.session.flush()  # Get the customer ID
        
        # Parse date
        try:
            booking_date = datetime.strptime(datetime_data['date'], '%m/%d/%Y').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use MM/DD/YYYY'}), 400
        
        # Calculate estimated price
        service_type = service_data
        base_price = SERVICE_PRICING.get(service_type, {}).get('base_price', 100)
        estimated_price = base_price  # Could add logic for property type, etc.
        
        # Create booking
        booking = Booking(
            customer_id=customer.id,
            service_type=service_type,
            property_type=data.get('propertyType', 'residential'),
            address=location_data.get('address'),
            city=location_data.get('city'),
            zip_code=location_data.get('zipCode'),
            latitude=location_data.get('latitude'),
            longitude=location_data.get('longitude'),
            preferred_date=booking_date,
            preferred_time=datetime_data['time'],
            notes=data.get('notes'),
            estimated_price=estimated_price,
            status='pending'
        )
        
        db.session.add(booking)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Booking created successfully',
            'booking_id': booking.id,
            'booking': booking.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/bookings', methods=['GET'])
def get_bookings():
    """Get all bookings (for admin dashboard)"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        status = request.args.get('status')
        service_type = request.args.get('service_type')
        
        query = Booking.query
        
        if status:
            query = query.filter(Booking.status == status)
        if service_type:
            query = query.filter(Booking.service_type == service_type)
        
        bookings = query.order_by(Booking.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'bookings': [booking.to_dict() for booking in bookings.items],
            'total': bookings.total,
            'pages': bookings.pages,
            'current_page': page
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/bookings/<int:booking_id>', methods=['GET'])
def get_booking(booking_id):
    """Get a specific booking"""
    try:
        booking = Booking.query.get_or_404(booking_id)
        return jsonify(booking.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/bookings/<int:booking_id>', methods=['PUT'])
def update_booking(booking_id):
    """Update booking status (for admin)"""
    try:
        booking = Booking.query.get_or_404(booking_id)
        data = request.get_json()
        
        if 'status' in data:
            booking.status = data['status']
        if 'notes' in data:
            booking.notes = data['notes']
        if 'estimated_price' in data:
            booking.estimated_price = data['estimated_price']
        
        booking.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Booking updated successfully',
            'booking': booking.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/upload-photos', methods=['POST'])
def upload_photos():
    """Upload before/after photos"""
    try:
        # Check if files are present
        if 'beforePhoto' not in request.files or 'afterPhoto' not in request.files:
            return jsonify({'error': 'Both before and after photos are required'}), 400
        
        before_file = request.files['beforePhoto']
        after_file = request.files['afterPhoto']
        service_type = request.form.get('photoService')
        description = request.form.get('photoDescription', '')
        booking_id = request.form.get('bookingId')  # Optional, for linking to specific booking
        
        if not service_type:
            return jsonify({'error': 'Service type is required'}), 400
        
        # Validate files
        if before_file.filename == '' or after_file.filename == '':
            return jsonify({'error': 'No files selected'}), 400
        
        if not (allowed_file(before_file.filename) and allowed_file(after_file.filename)):
            return jsonify({'error': 'Invalid file type. Only PNG, JPG, JPEG, and GIF are allowed'}), 400
        
        # Create upload directory
        upload_dir = os.path.join(current_app.static_folder, 'uploads', 'photos')
        os.makedirs(upload_dir, exist_ok=True)
        
        uploaded_photos = []
        
        # Process both photos
        for photo_file, photo_type in [(before_file, 'before'), (after_file, 'after')]:
            # Generate unique filename
            file_extension = photo_file.filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}_{photo_type}.{file_extension}"
            file_path = os.path.join(upload_dir, unique_filename)
            
            # Save file
            photo_file.save(file_path)
            
            # Create database record
            if booking_id:
                # Link to specific booking
                photo_record = BookingPhoto(
                    booking_id=int(booking_id),
                    photo_type=photo_type,
                    filename=unique_filename,
                    original_filename=photo_file.filename,
                    file_path=f'/uploads/photos/{unique_filename}',
                    description=description
                )
            else:
                # Add to public gallery
                photo_record = GalleryPhoto(
                    service_type=service_type,
                    photo_type=photo_type,
                    filename=unique_filename,
                    original_filename=photo_file.filename,
                    file_path=f'/uploads/photos/{unique_filename}',
                    description=description,
                    title=f"{SERVICE_PRICING.get(service_type, {}).get('name', service_type)} - {photo_type.title()}"
                )
            
            db.session.add(photo_record)
            uploaded_photos.append(photo_record.to_dict())
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Photos uploaded successfully',
            'photos': uploaded_photos
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/gallery-photos', methods=['GET'])
def get_gallery_photos():
    """Get photos for the public gallery"""
    try:
        service_type = request.args.get('service_type')
        
        query = GalleryPhoto.query
        if service_type:
            query = query.filter(GalleryPhoto.service_type == service_type)
        
        photos = query.order_by(GalleryPhoto.uploaded_at.desc()).all()
        
        # Group photos by pairs (before/after)
        photo_pairs = {}
        for photo in photos:
            # Use a combination of service_type and upload time to group pairs
            pair_key = f"{photo.service_type}_{photo.uploaded_at.strftime('%Y%m%d_%H%M%S')}"
            if pair_key not in photo_pairs:
                photo_pairs[pair_key] = {}
            photo_pairs[pair_key][photo.photo_type] = photo.to_dict()
        
        # Convert to list format
        gallery_items = []
        for pair_key, pair in photo_pairs.items():
            if 'before' in pair and 'after' in pair:
                gallery_items.append({
                    'before': pair['before'],
                    'after': pair['after'],
                    'service_type': pair['before']['service_type'],
                    'title': pair['before']['title'] or pair['after']['title']
                })
        
        return jsonify({
            'gallery_items': gallery_items,
            'total': len(gallery_items)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/contact', methods=['POST'])
def contact_form():
    """Handle contact form submissions"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'email', 'subject', 'message']
        for field in required_fields:
            if field not in data or not data[field].strip():
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Here you would typically send an email or save to database
        # For now, we'll just log the contact form submission
        contact_data = {
            'name': data['name'],
            'email': data['email'],
            'phone': data.get('phone', ''),
            'subject': data['subject'],
            'message': data['message'],
            'submitted_at': datetime.utcnow().isoformat()
        }
        
        # In a real application, you would:
        # 1. Save to database
        # 2. Send email notification
        # 3. Send auto-reply to customer
        
        return jsonify({
            'success': True,
            'message': 'Thank you for your message. We will get back to you soon!'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/available-times', methods=['GET'])
def get_available_times():
    """Get available time slots for a specific date"""
    try:
        date_str = request.args.get('date')
        if not date_str:
            return jsonify({'error': 'Date parameter is required'}), 400
        
        try:
            requested_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        # Get existing bookings for the date
        existing_bookings = Booking.query.filter(
            Booking.preferred_date == requested_date,
            Booking.status.in_(['pending', 'confirmed', 'in_progress'])
        ).all()
        
        booked_times = [booking.preferred_time for booking in existing_bookings]
        
        # Define all possible time slots
        all_times = [
            '8:00 AM', '9:00 AM', '10:00 AM', '11:00 AM',
            '12:00 PM', '1:00 PM', '2:00 PM', '3:00 PM', '4:00 PM', '5:00 PM'
        ]
        
        # Filter out booked times
        available_times = [time for time in all_times if time not in booked_times]
        
        return jsonify({
            'available_times': available_times,
            'booked_times': booked_times,
            'date': date_str
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@booking_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get dashboard statistics"""
    try:
        # Total bookings
        total_bookings = Booking.query.count()
        
        # Bookings by status
        pending_bookings = Booking.query.filter(Booking.status == 'pending').count()
        confirmed_bookings = Booking.query.filter(Booking.status == 'confirmed').count()
        completed_bookings = Booking.query.filter(Booking.status == 'completed').count()
        
        # Total customers
        total_customers = Customer.query.count()
        
        # Recent bookings (last 7 days)
        from datetime import timedelta
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_bookings = Booking.query.filter(Booking.created_at >= week_ago).count()
        
        # Revenue (estimated)
        total_revenue = db.session.query(db.func.sum(Booking.estimated_price)).filter(
            Booking.status == 'completed'
        ).scalar() or 0
        
        return jsonify({
            'total_bookings': total_bookings,
            'pending_bookings': pending_bookings,
            'confirmed_bookings': confirmed_bookings,
            'completed_bookings': completed_bookings,
            'total_customers': total_customers,
            'recent_bookings': recent_bookings,
            'total_revenue': float(total_revenue)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

