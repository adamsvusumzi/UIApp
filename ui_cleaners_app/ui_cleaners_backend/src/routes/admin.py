from flask import Blueprint, request, jsonify, render_template_string
from datetime import datetime, timedelta
from src.models.user import db
from src.models.booking import Customer, Booking, BookingPhoto, GalleryPhoto

admin_bp = Blueprint('admin', __name__)

# Simple admin authentication (in production, use proper authentication)
ADMIN_PASSWORD = "admin123"

def check_admin_auth():
    """Simple admin authentication check"""
    auth_header = request.headers.get('Authorization')
    if not auth_header or auth_header != f"Bearer {ADMIN_PASSWORD}":
        return False
    return True

@admin_bp.route('/admin')
def admin_dashboard():
    """Admin dashboard HTML page"""
    admin_html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>U&I Cleaners - Admin Dashboard</title>
        <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: #f5f7fa;
                color: #333;
            }
            
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 1rem 2rem;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            
            .header h1 {
                font-size: 1.8rem;
                font-weight: 600;
            }
            
            .container {
                max-width: 1200px;
                margin: 2rem auto;
                padding: 0 1rem;
            }
            
            .stats-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 1.5rem;
                margin-bottom: 2rem;
            }
            
            .stat-card {
                background: white;
                padding: 1.5rem;
                border-radius: 12px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.05);
                border-left: 4px solid #667eea;
            }
            
            .stat-card h3 {
                color: #666;
                font-size: 0.9rem;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                margin-bottom: 0.5rem;
            }
            
            .stat-card .value {
                font-size: 2rem;
                font-weight: 700;
                color: #333;
            }
            
            .tabs {
                display: flex;
                background: white;
                border-radius: 12px;
                overflow: hidden;
                box-shadow: 0 4px 6px rgba(0,0,0,0.05);
                margin-bottom: 2rem;
            }
            
            .tab {
                flex: 1;
                padding: 1rem;
                text-align: center;
                cursor: pointer;
                background: white;
                border: none;
                font-size: 1rem;
                transition: all 0.3s ease;
            }
            
            .tab.active {
                background: #667eea;
                color: white;
            }
            
            .tab:hover {
                background: #f8f9fa;
            }
            
            .tab.active:hover {
                background: #5a6fd8;
            }
            
            .tab-content {
                display: none;
                background: white;
                border-radius: 12px;
                padding: 1.5rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.05);
            }
            
            .tab-content.active {
                display: block;
            }
            
            .table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 1rem;
            }
            
            .table th,
            .table td {
                padding: 0.75rem;
                text-align: left;
                border-bottom: 1px solid #e9ecef;
            }
            
            .table th {
                background: #f8f9fa;
                font-weight: 600;
                color: #495057;
            }
            
            .status-badge {
                padding: 0.25rem 0.75rem;
                border-radius: 20px;
                font-size: 0.8rem;
                font-weight: 500;
                text-transform: uppercase;
            }
            
            .status-pending {
                background: #fff3cd;
                color: #856404;
            }
            
            .status-confirmed {
                background: #d4edda;
                color: #155724;
            }
            
            .status-completed {
                background: #cce5ff;
                color: #004085;
            }
            
            .status-cancelled {
                background: #f8d7da;
                color: #721c24;
            }
            
            .btn {
                padding: 0.5rem 1rem;
                border: none;
                border-radius: 6px;
                cursor: pointer;
                font-size: 0.9rem;
                transition: all 0.3s ease;
            }
            
            .btn-primary {
                background: #667eea;
                color: white;
            }
            
            .btn-primary:hover {
                background: #5a6fd8;
            }
            
            .btn-success {
                background: #28a745;
                color: white;
            }
            
            .btn-success:hover {
                background: #218838;
            }
            
            .btn-danger {
                background: #dc3545;
                color: white;
            }
            
            .btn-danger:hover {
                background: #c82333;
            }
            
            .loading {
                text-align: center;
                padding: 2rem;
                color: #666;
            }
            
            .photo-grid {
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
                gap: 1rem;
                margin-top: 1rem;
            }
            
            .photo-item {
                background: white;
                border-radius: 8px;
                overflow: hidden;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            
            .photo-item img {
                width: 100%;
                height: 150px;
                object-fit: cover;
            }
            
            .photo-item .info {
                padding: 0.75rem;
            }
            
            .photo-item .info h4 {
                font-size: 0.9rem;
                margin-bottom: 0.25rem;
            }
            
            .photo-item .info p {
                font-size: 0.8rem;
                color: #666;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <h1><i class="fas fa-tachometer-alt"></i> U&I Cleaners Admin Dashboard</h1>
        </div>
        
        <div class="container">
            <!-- Stats Cards -->
            <div class="stats-grid">
                <div class="stat-card">
                    <h3>Total Bookings</h3>
                    <div class="value" id="totalBookings">-</div>
                </div>
                <div class="stat-card">
                    <h3>Pending Bookings</h3>
                    <div class="value" id="pendingBookings">-</div>
                </div>
                <div class="stat-card">
                    <h3>Total Customers</h3>
                    <div class="value" id="totalCustomers">-</div>
                </div>
                <div class="stat-card">
                    <h3>Total Revenue</h3>
                    <div class="value" id="totalRevenue">-</div>
                </div>
            </div>
            
            <!-- Tabs -->
            <div class="tabs">
                <button class="tab active" onclick="showTab('bookings')">
                    <i class="fas fa-calendar-check"></i> Bookings
                </button>
                <button class="tab" onclick="showTab('customers')">
                    <i class="fas fa-users"></i> Customers
                </button>
                <button class="tab" onclick="showTab('photos')">
                    <i class="fas fa-images"></i> Photos
                </button>
            </div>
            
            <!-- Bookings Tab -->
            <div id="bookings-tab" class="tab-content active">
                <h2><i class="fas fa-calendar-check"></i> Recent Bookings</h2>
                <div id="bookings-loading" class="loading">
                    <i class="fas fa-spinner fa-spin"></i> Loading bookings...
                </div>
                <div id="bookings-content" style="display: none;">
                    <table class="table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Customer</th>
                                <th>Service</th>
                                <th>Date & Time</th>
                                <th>Status</th>
                                <th>Price</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody id="bookings-table">
                        </tbody>
                    </table>
                </div>
            </div>
            
            <!-- Customers Tab -->
            <div id="customers-tab" class="tab-content">
                <h2><i class="fas fa-users"></i> Customer Management</h2>
                <div id="customers-loading" class="loading">
                    <i class="fas fa-spinner fa-spin"></i> Loading customers...
                </div>
                <div id="customers-content" style="display: none;">
                    <table class="table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Name</th>
                                <th>Email</th>
                                <th>Phone</th>
                                <th>Bookings</th>
                                <th>Joined</th>
                            </tr>
                        </thead>
                        <tbody id="customers-table">
                        </tbody>
                    </table>
                </div>
            </div>
            
            <!-- Photos Tab -->
            <div id="photos-tab" class="tab-content">
                <h2><i class="fas fa-images"></i> Photo Gallery Management</h2>
                <div id="photos-loading" class="loading">
                    <i class="fas fa-spinner fa-spin"></i> Loading photos...
                </div>
                <div id="photos-content" style="display: none;">
                    <div class="photo-grid" id="photos-grid">
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            // Admin Dashboard JavaScript
            let currentTab = 'bookings';
            
            // Initialize dashboard
            document.addEventListener('DOMContentLoaded', function() {
                loadStats();
                loadBookings();
            });
            
            function showTab(tabName) {
                // Hide all tabs
                document.querySelectorAll('.tab-content').forEach(tab => {
                    tab.classList.remove('active');
                });
                document.querySelectorAll('.tab').forEach(tab => {
                    tab.classList.remove('active');
                });
                
                // Show selected tab
                document.getElementById(tabName + '-tab').classList.add('active');
                event.target.classList.add('active');
                
                currentTab = tabName;
                
                // Load data for the selected tab
                if (tabName === 'bookings') {
                    loadBookings();
                } else if (tabName === 'customers') {
                    loadCustomers();
                } else if (tabName === 'photos') {
                    loadPhotos();
                }
            }
            
            async function loadStats() {
                try {
                    const response = await fetch('/api/stats');
                    const data = await response.json();
                    
                    document.getElementById('totalBookings').textContent = data.total_bookings;
                    document.getElementById('pendingBookings').textContent = data.pending_bookings;
                    document.getElementById('totalCustomers').textContent = data.total_customers;
                    document.getElementById('totalRevenue').textContent = '$' + data.total_revenue.toFixed(2);
                } catch (error) {
                    console.error('Error loading stats:', error);
                }
            }
            
            async function loadBookings() {
                const loading = document.getElementById('bookings-loading');
                const content = document.getElementById('bookings-content');
                const table = document.getElementById('bookings-table');
                
                loading.style.display = 'block';
                content.style.display = 'none';
                
                try {
                    const response = await fetch('/api/bookings');
                    const data = await response.json();
                    
                    table.innerHTML = '';
                    
                    data.bookings.forEach(booking => {
                        const row = document.createElement('tr');
                        row.innerHTML = `
                            <td>#${booking.id}</td>
                            <td>${booking.customer.first_name} ${booking.customer.last_name}</td>
                            <td>${formatServiceType(booking.service_type)}</td>
                            <td>${formatDateTime(booking.preferred_date, booking.preferred_time)}</td>
                            <td><span class="status-badge status-${booking.status}">${booking.status}</span></td>
                            <td>$${booking.estimated_price}</td>
                            <td>
                                <button class="btn btn-success" onclick="updateBookingStatus(${booking.id}, 'confirmed')">
                                    <i class="fas fa-check"></i>
                                </button>
                                <button class="btn btn-primary" onclick="updateBookingStatus(${booking.id}, 'completed')">
                                    <i class="fas fa-flag-checkered"></i>
                                </button>
                                <button class="btn btn-danger" onclick="updateBookingStatus(${booking.id}, 'cancelled')">
                                    <i class="fas fa-times"></i>
                                </button>
                            </td>
                        `;
                        table.appendChild(row);
                    });
                    
                    loading.style.display = 'none';
                    content.style.display = 'block';
                } catch (error) {
                    console.error('Error loading bookings:', error);
                    loading.innerHTML = '<i class="fas fa-exclamation-triangle"></i> Error loading bookings';
                }
            }
            
            async function loadCustomers() {
                // This would load customer data - for now showing placeholder
                const loading = document.getElementById('customers-loading');
                const content = document.getElementById('customers-content');
                
                loading.style.display = 'block';
                content.style.display = 'none';
                
                setTimeout(() => {
                    document.getElementById('customers-table').innerHTML = `
                        <tr>
                            <td colspan="6" style="text-align: center; color: #666;">
                                Customer management features coming soon...
                            </td>
                        </tr>
                    `;
                    loading.style.display = 'none';
                    content.style.display = 'block';
                }, 1000);
            }
            
            async function loadPhotos() {
                const loading = document.getElementById('photos-loading');
                const content = document.getElementById('photos-content');
                const grid = document.getElementById('photos-grid');
                
                loading.style.display = 'block';
                content.style.display = 'none';
                
                try {
                    const response = await fetch('/api/gallery-photos');
                    const data = await response.json();
                    
                    grid.innerHTML = '';
                    
                    if (data.gallery_items.length === 0) {
                        grid.innerHTML = '<p style="text-align: center; color: #666;">No photos uploaded yet.</p>';
                    } else {
                        data.gallery_items.forEach(item => {
                            const photoDiv = document.createElement('div');
                            photoDiv.className = 'photo-item';
                            photoDiv.innerHTML = `
                                <img src="${item.before.file_path}" alt="Before photo">
                                <div class="info">
                                    <h4>${item.title}</h4>
                                    <p>${formatServiceType(item.service_type)}</p>
                                </div>
                            `;
                            grid.appendChild(photoDiv);
                        });
                    }
                    
                    loading.style.display = 'none';
                    content.style.display = 'block';
                } catch (error) {
                    console.error('Error loading photos:', error);
                    loading.innerHTML = '<i class="fas fa-exclamation-triangle"></i> Error loading photos';
                }
            }
            
            async function updateBookingStatus(bookingId, status) {
                try {
                    const response = await fetch(`/api/bookings/${bookingId}`, {
                        method: 'PUT',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ status: status })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        // Reload bookings and stats
                        loadBookings();
                        loadStats();
                        
                        // Show success message
                        alert(`Booking #${bookingId} status updated to ${status}`);
                    } else {
                        alert('Error updating booking status: ' + data.error);
                    }
                } catch (error) {
                    console.error('Error updating booking:', error);
                    alert('Error updating booking status');
                }
            }
            
            function formatServiceType(serviceType) {
                const types = {
                    'lawn-care': 'Lawn Care',
                    'window-cleaning': 'Window Cleaning',
                    'car-wash': 'Car Wash'
                };
                return types[serviceType] || serviceType;
            }
            
            function formatDateTime(date, time) {
                const d = new Date(date);
                return d.toLocaleDateString() + ' at ' + time;
            }
        </script>
    </body>
    </html>
    """
    return render_template_string(admin_html)

@admin_bp.route('/admin/login', methods=['POST'])
def admin_login():
    """Simple admin login"""
    try:
        data = request.get_json()
        password = data.get('password')
        
        if password == ADMIN_PASSWORD:
            return jsonify({
                'success': True,
                'token': ADMIN_PASSWORD,
                'message': 'Login successful'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Invalid password'
            }), 401
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/customers', methods=['GET'])
def get_customers():
    """Get all customers for admin"""
    try:
        customers = Customer.query.order_by(Customer.created_at.desc()).all()
        
        customer_data = []
        for customer in customers:
            customer_info = customer.to_dict()
            customer_info['booking_count'] = len(customer.bookings)
            customer_data.append(customer_info)
        
        return jsonify({
            'customers': customer_data,
            'total': len(customer_data)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/bookings/today', methods=['GET'])
def get_todays_bookings():
    """Get today's bookings"""
    try:
        today = datetime.now().date()
        bookings = Booking.query.filter(
            Booking.preferred_date == today
        ).order_by(Booking.preferred_time).all()
        
        return jsonify({
            'bookings': [booking.to_dict() for booking in bookings],
            'total': len(bookings),
            'date': today.isoformat()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/admin/revenue', methods=['GET'])
def get_revenue_stats():
    """Get revenue statistics"""
    try:
        # This week
        week_start = datetime.now() - timedelta(days=7)
        week_revenue = db.session.query(db.func.sum(Booking.estimated_price)).filter(
            Booking.status == 'completed',
            Booking.created_at >= week_start
        ).scalar() or 0
        
        # This month
        month_start = datetime.now().replace(day=1)
        month_revenue = db.session.query(db.func.sum(Booking.estimated_price)).filter(
            Booking.status == 'completed',
            Booking.created_at >= month_start
        ).scalar() or 0
        
        # Total
        total_revenue = db.session.query(db.func.sum(Booking.estimated_price)).filter(
            Booking.status == 'completed'
        ).scalar() or 0
        
        return jsonify({
            'week_revenue': float(week_revenue),
            'month_revenue': float(month_revenue),
            'total_revenue': float(total_revenue)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

