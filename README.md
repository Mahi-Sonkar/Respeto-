# RESPETO - VIP Customer Management System

## Project Description
RESPETO is a web application for shopping mall organizations that automatically identifies and manages VIP customers through face recognition and transaction data management.

## Features
- **User Authentication**: Registration, login, and secure authentication
- **VIP Customer Identification**: Automatic face recognition for VIP customers
- **Invoice Management**: Create invoices with item management and automatic VIP discount application
- **Customer Management**: View VIP and regular customer details
- **Settings Configuration**: Configure store name, logo, VIP threshold amount, and discount percentage
- **Face Recognition**: Captures customer face on high-value transactions (₹10,000+)
- **Automatic VIP Upgrade**: Customers who spend ₹10,000+ are automatically upgraded to VIP status

## Technology Stack
- **Frontend**: HTML, CSS, JavaScript (No Bootstrap)
- **Backend**: Django (Python)
- **Database**: MySQL
- **Face Recognition**: face_recognition, opencv-python
- **Authentication**: Django Auth
- **Notifications**: JavaScript Alerts

## Installation Instructions

### Prerequisites
1. Python 3.8 or higher
2. MySQL Server installed and running
3. Visual Studio Code

### Step 1: Install MySQL and Create Database
1. Install MySQL from https://dev.mysql.com/downloads/installer/
2. Open MySQL Command Line or MySQL Workbench
3. Create database:
   ```sql
   CREATE DATABASE respeto_db;
   ```

### Step 2: Install Python Dependencies
Open PowerShell in the project directory and run:
```powershell
# Create virtual environment (optional but recommended)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

**Note**: Installing `dlib` and `face-recognition` on Windows can be challenging. If you face issues:
- Install Visual C++ Build Tools from https://visualstudio.microsoft.com/downloads/
- Or install pre-built wheels from https://github.com/z-mahmud22/Dlib_Windows_Python3.x

### Step 3: Configure Database
Edit `respeto/settings.py` and update MySQL password:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'respeto_db',
        'USER': 'root',
        'PASSWORD': 'YOUR_MYSQL_PASSWORD',  # Update this
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### Step 4: Run Migrations
```powershell
python manage.py makemigrations
python manage.py migrate
```

### Step 5: Create Superuser (Admin)
```powershell
python manage.py createsuperuser
```
Follow the prompts to create an admin account.

### Step 6: Run Development Server
```powershell
python manage.py runserver
```

### Step 7: Access the Application
Open your web browser and go to:
- **Home Page**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/

## Usage Guide

### 1. Home Page
- Click "Sign In" if you have an account
- Click "Register" to create a new account

### 2. After Login - Dashboard
You'll see navigation options:
- **Dashboard**: Empty page (as per requirements)
- **Invoice**: Create new invoices
- **Customer Details**: View VIP and regular customers
- **Settings**: Configure store settings

### 3. Create Invoice
1. Enter customer name and phone number
2. If phone number exists and customer is VIP, automatic notification appears
3. If phone number doesn't exist, face recognition modal opens
4. Add items with name, quantity, and price
5. VIP discount is applied automatically for VIP customers
6. Click "Save Invoice" to save
7. If total is ₹10,000 or more, face is automatically captured
8. Click "Print Bill" to print the invoice

### 4. Customer Details
- Switch between "VIP Customers" and "Regular Customers" tabs
- View complete customer information including:
  - Customer ID
  - Name
  - Phone Number
  - Total Spent
  - Registration Date

### 5. Settings
Configure:
- Store Name
- Store Logo (upload image)
- VIP Threshold Amount (default: ₹10,000)
- VIP Discount Percentage (default: 10%)

## Project Structure
```
respeto_project/
├── manage.py
├── requirements.txt
├── README.md
├── respeto/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── shop/
│   ├── __init__.py
│   ├── models.py      # Database models
│   ├── views.py       # View functions
│   ├── urls.py        # URL routing
│   ├── admin.py       # Admin configuration
│   └── apps.py
├── templates/
│   └── shop/
│       ├── base.html
│       ├── home.html
│       ├── login.html
│       ├── register.html
│       ├── dashboard.html
│       ├── invoice.html
│       ├── customer_details.html
│       └── settings.html
├── static/
│   └── (CSS, JS, Images)
└── media/
    ├── customer_faces/
    └── store_logos/
```

## Database Models

### StoreSettings
- Store name, logo
- VIP threshold amount
- VIP discount percentage

### Customer
- Customer ID (auto-generated: VIP00001 or CUS00001)
- Name, phone number
- VIP status
- Total spent
- Face encoding (for face recognition)
- Face image

### Invoice
- Invoice number (auto-generated: INV000001)
- Customer reference
- Date, subtotal, discount, total
- Created by user

### InvoiceItem
- Invoice reference
- Item name, quantity, price, total

## Face Recognition Features

### How it Works
1. **On Invoice Save** (if total ≥ ₹10,000):
   - Webcam automatically captures customer photo
   - Face is encoded and saved to database
   - Customer becomes eligible for face recognition

2. **On Phone Number Not Found**:
   - Face recognition modal opens
   - Customer can be identified by face
   - If matched with VIP, details are auto-filled

3. **VIP Recognition**:
   - Stored face encodings are compared
   - Best match within threshold is selected
   - VIP notification and discount applied

## Security Notes
- Change `SECRET_KEY` in `settings.py` for production
- Never commit sensitive data to version control
- Use environment variables for sensitive settings
- Enable HTTPS in production
- Set `DEBUG = False` in production

## Troubleshooting

### MySQL Connection Error
- Verify MySQL service is running
- Check username and password in settings.py
- Ensure database 'respeto_db' exists

### Face Recognition Not Working
- Ensure webcam permissions are granted
- face_recognition library requires proper installation of dlib
- Test with good lighting conditions

### Static Files Not Loading
Run: `python manage.py collectstatic`

## Support
For issues or questions, please refer to:
- Django Documentation: https://docs.djangoproject.com/
- face_recognition Documentation: https://github.com/ageitgey/face_recognition

## License
This project is for educational purposes.
