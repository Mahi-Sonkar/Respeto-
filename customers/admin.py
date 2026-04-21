from django.contrib import admin
from .models import Customer, VIPCustomer

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'email', 'created_at')

@admin.register(VIPCustomer)
class VIPCustomerAdmin(admin.ModelAdmin):
    list_display = ('customer', 'vip_id', 'activated_at', 'expires_at')
