import json
from decimal import Decimal
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import JsonResponse
from django.contrib import messages
from customers.models import Customer, VIPCustomer
from .models import Invoice
from settingsapp.models import StoreSettings
from .face_utils import capture_face_image, match_face

@login_required
def invoice_view(request):
    settings_obj = StoreSettings.get_solo()
    VIP_THRESHOLD = Decimal('10000')  # ₹10,000 threshold for VIP
    
    if request.method == 'POST':
        try:
            # Get form data
            customer_name = request.POST.get('customer_name', '').strip()
            phone = request.POST.get('phone', '').strip()
            
            if not customer_name or not phone:
                messages.error(request, 'Customer name and phone number are required.')
                return redirect('billing:invoice')
            
            # Process items and calculate total
            items = []
            names = request.POST.getlist('item_name')
            qtys = request.POST.getlist('item_qty')
            prices = request.POST.getlist('item_price')
            
            # Validate items
            valid_items = []
            for i in range(len(names)):
                name = names[i].strip()
                if name:  # Only process if item name is not empty
                    try:
                        qty = max(1, int(qtys[i] or 1))  # Ensure at least 1 quantity
                        price = max(0, Decimal(str(prices[i] or 0)))  # Ensure non-negative price
                        valid_items.append({
                            'name': name,
                            'qty': qty,
                            'price': float(price),
                            'total': float(qty * price)
                        })
                    except (ValueError, TypeError) as e:
                        messages.warning(request, f'Invalid quantity/price for item: {name}')
                        continue
            
            if not valid_items:
                messages.error(request, 'At least one valid item is required.')
                return redirect('billing:invoice')
            
            # Calculate totals
            subtotal = sum(Decimal(str(item['total'])) for item in valid_items)
            
            # Handle customer
            customer, created = Customer.objects.get_or_create(
                phone=phone,
                defaults={'name': customer_name}
            )
            
            # Update customer name if it was updated
            if not created and customer.name != customer_name:
                customer.name = customer_name
                customer.save()
            
            # Check VIP status and apply logic
            is_vip = False
            discount = Decimal('0')
            
            # Check if customer is already VIP
            try:
                vip_obj = customer.vip
                if vip_obj.expires_at > timezone.now():
                    is_vip = True
                    discount_percent = Decimal(str(settings_obj.vip_discount_percent))
                    discount = (subtotal * discount_percent) / Decimal('100')
            except VIPCustomer.DoesNotExist:
                # Check if total meets VIP threshold
                if subtotal >= VIP_THRESHOLD:
                    # Make customer VIP
                    expires = timezone.now() + timezone.timedelta(days=365)  # 1 year validity
                    VIPCustomer.objects.create(customer=customer, expires_at=expires)
                    is_vip = True
                    discount_percent = Decimal(str(settings_obj.vip_discount_percent))
                    discount = (subtotal * discount_percent) / Decimal('100')
                    messages.success(request, f'Congratulations! Customer is now a VIP member with {discount_percent}% discount.')
            
            final_total = subtotal - discount
            
            # Create invoice
            invoice = Invoice.objects.create(
                customer=customer,
                customer_name=customer_name,
                phone=phone,
                items_json=json.dumps(valid_items),
                total=subtotal,
                discount=discount,
                final_total=final_total,
                is_vip_applied=is_vip
            )
            
            # Add success message
            messages.success(request, f'Invoice #{invoice.id} created successfully!')
            if is_vip:
                messages.info(request, f'VIP discount of {discount_percent}% applied.')
            
            return redirect('billing:invoice_success', invoice_id=invoice.id)
            
        except Exception as e:
            messages.error(request, f'Error creating invoice: {str(e)}')
            return redirect('billing:invoice')
    
    # GET request - show empty form
    return render(request, 'billing/invoice.html', {
        'settings': settings_obj,
        'vip_threshold': VIP_THRESHOLD
    })
        
    return render(request, 'billing/invoice.html', {'settings': settings_obj})

@login_required
def check_vip_status(request):
    """Check if a phone number belongs to a VIP customer"""
    if request.method == 'POST':
        try:
            phone = request.POST.get('phone', '').strip()
            if not phone:
                return JsonResponse({'success': False, 'error': 'Phone number is required'}, status=400)
                
            customer = Customer.objects.filter(phone=phone).first()
            if not customer:
                return JsonResponse({
                    'success': True, 
                    'is_vip': False,
                    'message': 'Customer not found. Will be registered as new customer.'
                })
                
            # Check VIP status
            is_vip = False
            discount_percent = 0
            
            try:
                vip_obj = customer.vip
                if vip_obj.expires_at > timezone.now():
                    is_vip = True
                    discount_percent = float(StoreSettings.get_solo().vip_discount_percent)
            except VIPCustomer.DoesNotExist:
                pass
                
            return JsonResponse({
                'success': True,
                'is_vip': is_vip,
                'discount_percent': discount_percent,
                'customer_name': customer.name
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)


def invoice_success(request, invoice_id):
    """Display success page after invoice creation"""
    try:
        invoice = Invoice.objects.get(id=invoice_id)
        return render(request, 'billing/invoice_success.html', {
            'invoice': invoice,
            'is_vip': invoice.is_vip_applied,
            'discount_applied': invoice.discount > 0,
            'settings': StoreSettings.get_solo()
        })
    except Invoice.DoesNotExist:
        messages.error(request, 'Invoice not found.')
        return redirect('billing:invoice')

@login_required
def check_face_vip(request):
    """Capture face and check if it matches an active VIP customer"""
    try:
        photo_rel, enc_json = capture_face_image()
        if enc_json:
            matched = match_face(enc_json)
            if matched and VIPCustomer.objects.filter(customer=matched, expires_at__gt=timezone.now()).exists():
                discount_percent = float(StoreSettings.get_solo().vip_discount_percent)
                return JsonResponse({'success': True, 'is_vip': True, 'discount_percent': discount_percent})
        return JsonResponse({'success': True, 'is_vip': False, 'discount_percent': 0})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
