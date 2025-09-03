// Global Variables
let currentStep = 1;
let selectedDate = null;
let selectedTime = null;
let currentMonth = new Date().getMonth();
let currentYear = new Date().getFullYear();
let userLocation = null;

// DOM Elements
const hamburger = document.querySelector(".hamburger");
const navMenu = document.querySelector(".nav-menu");
const bookingForm = document.getElementById("bookingForm");
const calendarGrid = document.getElementById("calendarGrid");
const calendarTitle = document.getElementById("calendarTitle");
const timeSlots = document.querySelectorAll(".time-slot");
const galleryGrid = document.getElementById("galleryGrid");
const filterBtns = document.querySelectorAll(".filter-btn");
const photoUploadModal = document.getElementById("photoUploadModal");

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeNavigation();
    initializeBookingForm();
    initializeCalendar();
    initializeTimeSlots();
    initializeGallery();
    initializePhotoUpload();
    initializeContactForm();
    initializeSmoothScrolling();
});

// Navigation Functions
function initializeNavigation() {
    // Mobile menu toggle
    hamburger.addEventListener("click", () => {
        hamburger.classList.toggle("active");
        navMenu.classList.toggle("active");
    });

    // Close mobile menu when a link is clicked
    document.querySelectorAll(".nav-link").forEach(link => {
        link.addEventListener("click", () => {
            hamburger.classList.remove("active");
            navMenu.classList.remove("active");
        });
    });

    // Header scroll effect
    window.addEventListener('scroll', () => {
        const header = document.querySelector('.header');
        if (window.scrollY > 100) {
            header.style.background = 'rgba(255, 255, 255, 0.98)';
            header.style.boxShadow = '0 2px 20px rgba(0, 0, 0, 0.1)';
        } else {
            header.style.background = 'rgba(255, 255, 255, 0.95)';
            header.style.boxShadow = 'none';
        }
    });
}

// Smooth Scrolling
function initializeSmoothScrolling() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// Booking Form Functions
function initializeBookingForm() {
    if (!bookingForm) return;

    bookingForm.addEventListener('submit', handleBookingSubmit);
    
    // Service type change handler
    const serviceTypeSelect = document.getElementById('serviceType');
    if (serviceTypeSelect) {
        serviceTypeSelect.addEventListener('change', updateServiceInfo);
    }
}

function openBookingForm(serviceType) {
    const serviceTypeSelect = document.getElementById('serviceType');
    if (serviceTypeSelect && serviceType) {
        serviceTypeSelect.value = serviceType;
        updateServiceInfo();
    }
    
    // Scroll to booking section
    document.getElementById('booking').scrollIntoView({
        behavior: 'smooth'
    });
}

function updateServiceInfo() {
    const serviceType = document.getElementById('serviceType').value;
    // Update form based on selected service
    // This could include different pricing, requirements, etc.
    console.log('Service selected:', serviceType);
}

function nextStep() {
    if (validateCurrentStep()) {
        if (currentStep < 5) {
            currentStep++;
            updateFormStep();
        }
    }
}

function prevStep() {
    if (currentStep > 1) {
        currentStep--;
        updateFormStep();
    }
}

function updateFormStep() {
    // Hide all steps
    document.querySelectorAll('.form-step').forEach(step => {
        step.classList.remove('active');
    });
    
    // Show current step
    const currentStepElement = document.querySelector(`[data-step="${currentStep}"]`);
    if (currentStepElement) {
        currentStepElement.classList.add('active');
    }
    
    // Update progress indicators
    document.querySelectorAll('.progress-step').forEach((step, index) => {
        step.classList.remove('active', 'completed');
        if (index + 1 === currentStep) {
            step.classList.add('active');
        } else if (index + 1 < currentStep) {
            step.classList.add('completed');
        }
    });
    
    // Update booking summary if on final step
    if (currentStep === 5) {
        updateBookingSummary();
    }
}

function validateCurrentStep() {
    const currentStepElement = document.querySelector(`[data-step="${currentStep}"]`);
    if (!currentStepElement) return false;
    
    const requiredFields = currentStepElement.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.style.borderColor = '#ef4444';
            isValid = false;
        } else {
            field.style.borderColor = '#e2e8f0';
        }
    });
    
    // Additional validation for specific steps
    if (currentStep === 3) {
        // Validate location
        const address = document.getElementById('address').value;
        const city = document.getElementById('city').value;
        const zipCode = document.getElementById('zipCode').value;
        
        if (!userLocation && (!address || !city || !zipCode)) {
            showNotification('Please provide a location or use GPS', 'error');
            isValid = false;
        }
    }
    
    if (currentStep === 4) {
        // Validate date and time selection
        if (!selectedDate || !selectedTime) {
            showNotification('Please select both date and time', 'error');
            isValid = false;
        }
    }
    
    if (!isValid) {
        showNotification('Please fill in all required fields', 'error');
    }
    
    return isValid;
}

function updateBookingSummary() {
    const summaryContainer = document.getElementById('bookingSummary');
    if (!summaryContainer) return;
    
    const formData = new FormData(bookingForm);
    const serviceType = formData.get('serviceType');
    const firstName = formData.get('firstName');
    const lastName = formData.get('lastName');
    const phone = formData.get('phone');
    const email = formData.get('email');
    const address = formData.get('address');
    const city = formData.get('city');
    const zipCode = formData.get('zipCode');
    
    const serviceNames = {
        'lawn-care': 'Lawn Care & Garden Maintenance',
        'window-cleaning': 'Professional Window Cleaning',
        'car-wash': 'Mobile Car Wash & Detailing'
    };
    
    const servicePricing = {
        'lawn-care': 'Starting from $80',
        'window-cleaning': 'Starting from $120',
        'car-wash': 'Starting from $60'
    };
    
    summaryContainer.innerHTML = `
        <div class="summary-item">
            <span class="summary-label">Service:</span>
            <span class="summary-value">${serviceNames[serviceType] || 'Not selected'}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Customer:</span>
            <span class="summary-value">${firstName} ${lastName}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Phone:</span>
            <span class="summary-value">${phone}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Email:</span>
            <span class="summary-value">${email}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Location:</span>
            <span class="summary-value">${address ? `${address}, ${city} ${zipCode}` : 'GPS Location'}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Date & Time:</span>
            <span class="summary-value">${selectedDate} at ${selectedTime}</span>
        </div>
        <div class="summary-item">
            <span class="summary-label">Estimated Price:</span>
            <span class="summary-value">${servicePricing[serviceType] || 'Contact for quote'}</span>
        </div>
    `;
}

function handleBookingSubmit(e) {
    e.preventDefault();
    
    if (!validateCurrentStep()) {
        return;
    }
    
    const formData = new FormData(bookingForm);
    const bookingData = {
        service: formData.get('serviceType'),
        customer: {
            firstName: formData.get('firstName'),
            lastName: formData.get('lastName'),
            phone: formData.get('phone'),
            email: formData.get('email')
        },
        location: userLocation || {
            address: formData.get('address'),
            city: formData.get('city'),
            zipCode: formData.get('zipCode')
        },
        datetime: {
            date: selectedDate,
            time: selectedTime
        },
        notes: formData.get('serviceNotes'),
        propertyType: formData.get('propertyType')
    };
    
    // Show loading state
    const submitBtn = document.querySelector('.form-nav-btn.submit');
    const originalText = submitBtn.textContent;
    submitBtn.textContent = 'Processing...';
    submitBtn.disabled = true;
    
    // Submit to backend API
    fetch('/api/bookings', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(bookingData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Booking submitted successfully! We will contact you shortly.', 'success');
            
            // Reset form
            bookingForm.reset();
            currentStep = 1;
            selectedDate = null;
            selectedTime = null;
            updateFormStep();
            
            // Scroll to top
            window.scrollTo({ top: 0, behavior: 'smooth' });
        } else {
            showNotification(data.error || 'Failed to submit booking. Please try again.', 'error');
        }
    })
    .catch(error => {
        console.error('Booking submission error:', error);
        showNotification('Failed to submit booking. Please check your connection and try again.', 'error');
    })
    .finally(() => {
        // Reset button
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
    });
}

// Calendar Functions
function initializeCalendar() {
    if (!calendarGrid) return;
    
    generateCalendar();
    
    // Calendar navigation
    document.getElementById('prevMonth')?.addEventListener('click', () => {
        currentMonth--;
        if (currentMonth < 0) {
            currentMonth = 11;
            currentYear--;
        }
        generateCalendar();
    });
    
    document.getElementById('nextMonth')?.addEventListener('click', () => {
        currentMonth++;
        if (currentMonth > 11) {
            currentMonth = 0;
            currentYear++;
        }
        generateCalendar();
    });
}

function generateCalendar() {
    const monthNames = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ];
    
    const daysInMonth = new Date(currentYear, currentMonth + 1, 0).getDate();
    const firstDay = new Date(currentYear, currentMonth, 1).getDay();
    const today = new Date();
    
    // Update calendar title
    if (calendarTitle) {
        calendarTitle.textContent = `${monthNames[currentMonth]} ${currentYear}`;
    }
    
    // Clear calendar grid
    calendarGrid.innerHTML = '';
    
    // Add day headers
    const dayHeaders = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
    dayHeaders.forEach(day => {
        const dayHeader = document.createElement('div');
        dayHeader.className = 'calendar-day-header';
        dayHeader.textContent = day;
        dayHeader.style.fontWeight = '600';
        dayHeader.style.color = '#64748b';
        dayHeader.style.padding = '0.5rem';
        dayHeader.style.textAlign = 'center';
        calendarGrid.appendChild(dayHeader);
    });
    
    // Add empty cells for days before the first day of the month
    for (let i = 0; i < firstDay; i++) {
        const emptyDay = document.createElement('div');
        emptyDay.className = 'calendar-day disabled';
        calendarGrid.appendChild(emptyDay);
    }
    
    // Add days of the month
    for (let day = 1; day <= daysInMonth; day++) {
        const dayElement = document.createElement('div');
        dayElement.className = 'calendar-day';
        dayElement.textContent = day;
        
        const dayDate = new Date(currentYear, currentMonth, day);
        
        // Disable past dates
        if (dayDate < today.setHours(0, 0, 0, 0)) {
            dayElement.classList.add('disabled');
        } else {
            dayElement.addEventListener('click', () => selectDate(dayDate, dayElement));
        }
        
        calendarGrid.appendChild(dayElement);
    }
}

function selectDate(date, element) {
    // Remove previous selection
    document.querySelectorAll('.calendar-day.selected').forEach(day => {
        day.classList.remove('selected');
    });
    
    // Add selection to clicked day
    element.classList.add('selected');
    
    // Store selected date
    selectedDate = date.toLocaleDateString();
    document.getElementById('selectedDate').value = selectedDate;
    
    console.log('Date selected:', selectedDate);
}

// Time Slots Functions
function initializeTimeSlots() {
    document.querySelectorAll('.time-slot').forEach(slot => {
        slot.addEventListener('click', () => selectTimeSlot(slot));
    });
}

function selectTimeSlot(slot) {
    if (slot.classList.contains('unavailable')) return;
    
    // Remove previous selection
    document.querySelectorAll('.time-slot.selected').forEach(timeSlot => {
        timeSlot.classList.remove('selected');
    });
    
    // Add selection to clicked slot
    slot.classList.add('selected');
    
    // Store selected time
    selectedTime = slot.textContent;
    document.getElementById('selectedTime').value = slot.dataset.time;
    
    console.log('Time selected:', selectedTime);
}

// Location Functions
function getCurrentLocation() {
    const locationBtn = document.getElementById('useGPS');
    const originalText = locationBtn.innerHTML;
    
    locationBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Getting Location...';
    locationBtn.disabled = true;
    
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            (position) => {
                userLocation = {
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude
                };
                
                // Show map container
                const mapContainer = document.getElementById('mapContainer');
                if (mapContainer) {
                    mapContainer.style.display = 'block';
                    
                    // Update map placeholder
                    const mapPlaceholder = document.getElementById('map');
                    mapPlaceholder.innerHTML = `
                        <i class="fas fa-map-marker-alt"></i>
                        <p>Location acquired: ${userLocation.latitude.toFixed(4)}, ${userLocation.longitude.toFixed(4)}</p>
                        <small>We'll use this location for your service</small>
                    `;
                }
                
                // Clear manual address fields
                document.getElementById('address').value = '';
                document.getElementById('city').value = '';
                document.getElementById('zipCode').value = '';
                
                locationBtn.innerHTML = '<i class="fas fa-check"></i> Location Acquired';
                locationBtn.style.background = '#10b981';
                
                showNotification('Location acquired successfully!', 'success');
            },
            (error) => {
                console.error('Geolocation error:', error);
                locationBtn.innerHTML = originalText;
                locationBtn.disabled = false;
                
                let errorMessage = 'Unable to get your location. ';
                switch(error.code) {
                    case error.PERMISSION_DENIED:
                        errorMessage += 'Please allow location access and try again.';
                        break;
                    case error.POSITION_UNAVAILABLE:
                        errorMessage += 'Location information is unavailable.';
                        break;
                    case error.TIMEOUT:
                        errorMessage += 'Location request timed out.';
                        break;
                    default:
                        errorMessage += 'An unknown error occurred.';
                        break;
                }
                
                showNotification(errorMessage, 'error');
            }
        );
    } else {
        locationBtn.innerHTML = originalText;
        locationBtn.disabled = false;
        showNotification('Geolocation is not supported by this browser.', 'error');
    }
}

// Gallery Functions
function initializeGallery() {
    if (!filterBtns.length) return;
    
    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => filterGallery(btn.dataset.filter, btn));
    });
}

function filterGallery(filter, activeBtn) {
    // Update active filter button
    filterBtns.forEach(btn => btn.classList.remove('active'));
    activeBtn.classList.add('active');
    
    // Filter gallery items
    const galleryItems = document.querySelectorAll('.gallery-item');
    galleryItems.forEach(item => {
        if (filter === 'all' || item.dataset.category === filter) {
            item.style.display = 'block';
            item.style.animation = 'fadeInUp 0.5s ease';
        } else {
            item.style.display = 'none';
        }
    });
}

// Photo Upload Functions
function initializePhotoUpload() {
    const beforePhotoInput = document.getElementById('beforePhoto');
    const afterPhotoInput = document.getElementById('afterPhoto');
    const photoUploadForm = document.getElementById('photoUploadForm');
    
    if (beforePhotoInput) {
        beforePhotoInput.addEventListener('change', (e) => handlePhotoPreview(e, 'beforePreview'));
    }
    
    if (afterPhotoInput) {
        afterPhotoInput.addEventListener('change', (e) => handlePhotoPreview(e, 'afterPreview'));
    }
    
    if (photoUploadForm) {
        photoUploadForm.addEventListener('submit', handlePhotoUpload);
    }
}

function openPhotoUpload() {
    if (photoUploadModal) {
        photoUploadModal.style.display = 'block';
        document.body.style.overflow = 'hidden';
    }
}

function closePhotoUpload() {
    if (photoUploadModal) {
        photoUploadModal.style.display = 'none';
        document.body.style.overflow = 'auto';
        
        // Reset form
        document.getElementById('photoUploadForm').reset();
        document.getElementById('beforePreview').style.display = 'none';
        document.getElementById('afterPreview').style.display = 'none';
    }
}

function handlePhotoPreview(event, previewId) {
    const file = event.target.files[0];
    const preview = document.getElementById(previewId);
    
    if (file && preview) {
        const reader = new FileReader();
        reader.onload = function(e) {
            preview.innerHTML = `<img src="${e.target.result}" alt="Preview">`;
            preview.style.display = 'block';
        };
        reader.readAsDataURL(file);
    }
}

function handlePhotoUpload(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const beforePhoto = formData.get('beforePhoto');
    const afterPhoto = formData.get('afterPhoto');
    const serviceType = formData.get('photoService');
    const description = formData.get('photoDescription');
    
    if (!beforePhoto || !afterPhoto || !serviceType) {
        showNotification('Please fill in all required fields and select photos.', 'error');
        return;
    }
    
    // Show loading state
    const submitBtn = e.target.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.textContent = 'Uploading...';
    submitBtn.disabled = true;
    
    // Submit to backend API
    fetch('/api/upload-photos', {
        method: 'POST',
        body: formData  // FormData automatically sets correct Content-Type for file uploads
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Photos uploaded successfully! Thank you for sharing.', 'success');
            
            // Reset and close modal
            closePhotoUpload();
        } else {
            showNotification(data.error || 'Failed to upload photos. Please try again.', 'error');
        }
    })
    .catch(error => {
        console.error('Photo upload error:', error);
        showNotification('Failed to upload photos. Please check your connection and try again.', 'error');
    })
    .finally(() => {
        // Reset button
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
    });
}

// Contact Form Functions
function initializeContactForm() {
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', handleContactSubmit);
    }
}

function handleContactSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const contactData = {
        name: formData.get('name'),
        email: formData.get('email'),
        phone: formData.get('phone'),
        subject: formData.get('subject'),
        message: formData.get('message')
    };
    
    // Show loading state
    const submitBtn = e.target.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;
    submitBtn.textContent = 'Sending...';
    submitBtn.disabled = true;
    
    // Submit to backend API
    fetch('/api/contact', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(contactData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Message sent successfully! We will get back to you soon.', 'success');
            
            // Reset form
            e.target.reset();
        } else {
            showNotification(data.error || 'Failed to send message. Please try again.', 'error');
        }
    })
    .catch(error => {
        console.error('Contact form error:', error);
        showNotification('Failed to send message. Please check your connection and try again.', 'error');
    })
    .finally(() => {
        // Reset button
        submitBtn.textContent = originalText;
        submitBtn.disabled = false;
    });
}

// Utility Functions
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <i class="fas fa-${getNotificationIcon(type)}"></i>
            <span>${message}</span>
        </div>
        <button class="notification-close" onclick="this.parentElement.remove()">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${getNotificationColor(type)};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        z-index: 10000;
        display: flex;
        align-items: center;
        gap: 1rem;
        max-width: 400px;
        animation: slideInRight 0.3s ease;
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentElement) {
            notification.style.animation = 'slideOutRight 0.3s ease';
            setTimeout(() => notification.remove(), 300);
        }
    }, 5000);
}

function getNotificationIcon(type) {
    const icons = {
        success: 'check-circle',
        error: 'exclamation-circle',
        warning: 'exclamation-triangle',
        info: 'info-circle'
    };
    return icons[type] || icons.info;
}

function getNotificationColor(type) {
    const colors = {
        success: '#10b981',
        error: '#ef4444',
        warning: '#f59e0b',
        info: '#3b82f6'
    };
    return colors[type] || colors.info;
}

// Add notification animations to CSS
const notificationStyles = document.createElement('style');
notificationStyles.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .notification-content {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        flex: 1;
    }
    
    .notification-close {
        background: none;
        border: none;
        color: white;
        cursor: pointer;
        padding: 0.25rem;
        border-radius: 4px;
        transition: background 0.2s ease;
    }
    
    .notification-close:hover {
        background: rgba(255, 255, 255, 0.2);
    }
`;
document.head.appendChild(notificationStyles);

// Close modal when clicking outside
window.addEventListener('click', (e) => {
    if (e.target === photoUploadModal) {
        closePhotoUpload();
    }
});

// Keyboard navigation for modals
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && photoUploadModal && photoUploadModal.style.display === 'block') {
        closePhotoUpload();
    }
});

// Form validation helpers
function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function validatePhone(phone) {
    const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
    return phoneRegex.test(phone.replace(/\D/g, ''));
}

// Auto-format phone numbers
document.addEventListener('input', (e) => {
    if (e.target.type === 'tel') {
        let value = e.target.value.replace(/\D/g, '');
        if (value.length >= 6) {
            value = value.replace(/(\d{3})(\d{3})(\d{4})/, '($1) $2-$3');
        } else if (value.length >= 3) {
            value = value.replace(/(\d{3})(\d{0,3})/, '($1) $2');
        }
        e.target.value = value;
    }
});

// Lazy loading for images
function initializeLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                imageObserver.unobserve(img);
            }
        });
    });
    
    images.forEach(img => imageObserver.observe(img));
}

// Initialize lazy loading when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeLazyLoading);
} else {
    initializeLazyLoading();
}

// Performance monitoring
function logPerformance() {
    if ('performance' in window) {
        window.addEventListener('load', () => {
            setTimeout(() => {
                const perfData = performance.getEntriesByType('navigation')[0];
                console.log('Page load time:', perfData.loadEventEnd - perfData.loadEventStart, 'ms');
            }, 0);
        });
    }
}

logPerformance();

