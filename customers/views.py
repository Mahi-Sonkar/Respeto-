from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseNotAllowed
from django.utils import timezone
from .models import Customer, VIPCustomer
from settingsapp.models import StoreSettings

@login_required
def customers_view(request):
    now = timezone.now()
    vips = VIPCustomer.objects.select_related('customer').filter(expires_at__gt=now)
    customers = Customer.objects.filter(vip__isnull=True)
    return render(request, 'customers/customers.html', {'vips': vips, 'customers': customers})

@login_required
def delete_customer(request, pk):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    obj = get_object_or_404(Customer, pk=pk)
    obj.delete()
    return redirect('customers')

@login_required
def delete_vip(request, pk):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    obj = get_object_or_404(VIPCustomer, pk=pk)
    obj.delete()
    return redirect('customers')

@login_required
def is_vip_status(request):
    phone = request.GET.get('phone')
    settings_obj = StoreSettings.get_solo()
    is_vip = False
    if phone:
        cust = Customer.objects.filter(phone=phone).first()
        if cust:
            is_vip = VIPCustomer.objects.filter(customer=cust, expires_at__gt=timezone.now()).exists()
    return JsonResponse({'is_vip': is_vip, 'discount_percent': float(settings_obj.vip_discount_percent) if is_vip else 0})
