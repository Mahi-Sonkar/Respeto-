from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from decimal import Decimal
import json
import base64
import numpy as np
from datetime import datetime
from .models import StoreSettings, Customer, Invoice, InvoiceItem

# Face recognition imports
try:
    import face_recognition
    import cv2
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False


def home(request):
    """Home page with RESPETO logo and sign in/register buttons"""
    if request.user.is_authenticated:
        return redirect('shop:dashboard')
    return render(request, 'shop/home.html')


def register(request):
    """User registration page"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return render(request, 'shop/register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists!')
            return render(request, 'shop/register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists!')
            return render(request, 'shop/register.html')

        user = User.objects.create_user(username=username, email=email, password=password)
        login(request, user)
        messages.success(request, 'Registration successful!')
        return redirect('shop:dashboard')

    return render(request, 'shop/register.html')


def login_view(request):
    """User login page"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Try to find user by email
        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None

        if user is not None:
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('shop:dashboard')
        else:
            messages.error(request, 'Invalid email or password!')

    return render(request, 'shop/login.html')


def logout_view(request):
    """User logout"""
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('shop:home')


@login_required
def dashboard(request):
    """Dashboard page (empty for now as per requirements)"""
    return render(request, 'shop/dashboard.html')


@login_required
def invoice_page(request):
    """Invoice/billing page"""
    store_settings = StoreSettings.get_settings()
    return render(request, 'shop/invoice.html', {
        'store_settings': store_settings,
        'today': datetime.now().strftime('%Y-%m-%d')
    })


@login_required
def customer_details(request):
    """Customer details page showing both VIP and regular customers"""
    vip_customers = Customer.objects.filter(is_vip=True)
    regular_customers = Customer.objects.filter(is_vip=False)
    
    return render(request, 'shop/customer_details.html', {
        'vip_customers': vip_customers,
        'regular_customers': regular_customers
    })


@login_required
def settings_page(request):
    """Store settings page"""
    store_settings = StoreSettings.get_settings()
    
    if request.method == 'POST':
        store_settings.store_name = request.POST.get('store_name')
        store_settings.vip_threshold_amount = Decimal(request.POST.get('vip_threshold_amount', 10000))
        store_settings.vip_discount_percentage = Decimal(request.POST.get('vip_discount_percentage', 10))
        
        if request.FILES.get('store_logo'):
            store_settings.store_logo = request.FILES['store_logo']
        
        store_settings.save()
        messages.success(request, 'Settings updated successfully!')
        return redirect('shop:settings')
    
    return render(request, 'shop/settings.html', {'store_settings': store_settings})


@login_required
@csrf_exempt
def check_vip(request):
    """Check if customer is VIP by phone number"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            phone_number = data.get('phone_number')
            
            if not phone_number:
                return JsonResponse({'error': 'Phone number required'}, status=400)
            
            try:
                customer = Customer.objects.get(phone_number=phone_number)
                store_settings = StoreSettings.get_settings()
                
                return JsonResponse({
                    'exists': True,
                    'is_vip': customer.is_vip,
                    'customer_id': customer.customer_id,
                    'name': customer.name,
                    'total_spent': float(customer.total_spent),
                    'vip_discount': float(store_settings.vip_discount_percentage) if customer.is_vip else 0,
                    'message': 'VIP Customer detected!' if customer.is_vip else 'Regular Customer'
                })
            except Customer.DoesNotExist:
                return JsonResponse({
                    'exists': False,
                    'message': 'New Customer'
                })
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request method'}, status=400)


@login_required
@csrf_exempt
def save_invoice(request):
    """Save invoice and update customer VIP status"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            customer_name = data.get('customer_name')
            phone_number = data.get('phone_number')
            items = data.get('items', [])
            subtotal = Decimal(str(data.get('subtotal', 0)))
            discount_percentage = Decimal(str(data.get('discount_percentage', 0)))
            discount_amount = Decimal(str(data.get('discount_amount', 0)))
            total = Decimal(str(data.get('total', 0)))
            face_data = data.get('face_data')
            
            if not customer_name or not phone_number or not items:
                return JsonResponse({'error': 'Missing required fields'}, status=400)
            
            with transaction.atomic():
                # Get or create customer
                customer, created = Customer.objects.get_or_create(
                    phone_number=phone_number,
                    defaults={'name': customer_name}
                )
                
                # Update customer's total spent
                customer.total_spent += total
                
                # Check if customer should be upgraded to VIP
                store_settings = StoreSettings.get_settings()
                if not customer.is_vip and customer.total_spent >= store_settings.vip_threshold_amount:
                    customer.is_vip = True
                    # Regenerate customer ID to VIP format
                    customer.customer_id = ''  # Reset to trigger regeneration
                
                # Save face data if provided
                if face_data and FACE_RECOGNITION_AVAILABLE:
                    customer.face_encoding = face_data
                
                customer.save()
                
                # Create invoice
                invoice = Invoice.objects.create(
                    customer=customer,
                    subtotal=subtotal,
                    discount_percentage=discount_percentage,
                    discount_amount=discount_amount,
                    total=total,
                    created_by=request.user
                )
                
                # Create invoice items
                for item in items:
                    InvoiceItem.objects.create(
                        invoice=invoice,
                        item_name=item['name'],
                        quantity=item['quantity'],
                        price=Decimal(str(item['price'])),
                        total=Decimal(str(item['total']))
                    )
                
                return JsonResponse({
                    'success': True,
                    'invoice_number': invoice.invoice_number,
                    'customer_id': customer.customer_id,
                    'is_vip': customer.is_vip,
                    'message': 'Invoice saved successfully!',
                    'vip_upgraded': customer.is_vip and created == False
                })
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request method'}, status=400)


@login_required
@csrf_exempt
def capture_face(request):
    """Capture face from webcam and encode it"""
    if not FACE_RECOGNITION_AVAILABLE:
        return JsonResponse({'error': 'Face recognition not available'}, status=500)
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            image_data = data.get('image')
            
            if not image_data:
                return JsonResponse({'error': 'No image data provided'}, status=400)
            
            # Decode base64 image
            image_data = image_data.split(',')[1] if ',' in image_data else image_data
            image_bytes = base64.b64decode(image_data)
            
            # Convert to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Find faces and encode
            face_locations = face_recognition.face_locations(rgb_img)
            
            if len(face_locations) == 0:
                return JsonResponse({'error': 'No face detected'}, status=400)
            
            if len(face_locations) > 1:
                return JsonResponse({'error': 'Multiple faces detected'}, status=400)
            
            face_encodings = face_recognition.face_encodings(rgb_img, face_locations)
            face_encoding = face_encodings[0]
            
            # Convert encoding to list for JSON serialization
            encoding_list = face_encoding.tolist()
            encoding_str = json.dumps(encoding_list)
            
            return JsonResponse({
                'success': True,
                'face_encoding': encoding_str,
                'message': 'Face captured successfully!'
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request method'}, status=400)


@login_required
@csrf_exempt
def match_face(request):
    """Match captured face with existing VIP customers"""
    if not FACE_RECOGNITION_AVAILABLE:
        return JsonResponse({'error': 'Face recognition not available'}, status=500)
    
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            image_data = data.get('image')
            
            if not image_data:
                return JsonResponse({'error': 'No image data provided'}, status=400)
            
            # Decode base64 image
            image_data = image_data.split(',')[1] if ',' in image_data else image_data
            image_bytes = base64.b64decode(image_data)
            
            # Convert to numpy array
            nparr = np.frombuffer(image_bytes, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # Find faces and encode
            face_locations = face_recognition.face_locations(rgb_img)
            
            if len(face_locations) == 0:
                return JsonResponse({'error': 'No face detected'}, status=400)
            
            face_encodings = face_recognition.face_encodings(rgb_img, face_locations)
            captured_encoding = face_encodings[0]
            
            # Get all VIP customers with face encodings
            vip_customers = Customer.objects.filter(is_vip=True, face_encoding__isnull=False).exclude(face_encoding='')
            
            best_match = None
            best_distance = 0.6  # Threshold for face matching
            
            for customer in vip_customers:
                try:
                    stored_encoding = np.array(json.loads(customer.face_encoding))
                    distance = face_recognition.face_distance([stored_encoding], captured_encoding)[0]
                    
                    if distance < best_distance:
                        best_distance = distance
                        best_match = customer
                except:
                    continue
            
            if best_match:
                store_settings = StoreSettings.get_settings()
                return JsonResponse({
                    'match_found': True,
                    'customer_id': best_match.customer_id,
                    'name': best_match.name,
                    'phone_number': best_match.phone_number,
                    'total_spent': float(best_match.total_spent),
                    'vip_discount': float(store_settings.vip_discount_percentage),
                    'message': 'VIP Customer recognized!'
                })
            else:
                return JsonResponse({
                    'match_found': False,
                    'message': 'No matching VIP customer found'
                })
                
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request method'}, status=400)
