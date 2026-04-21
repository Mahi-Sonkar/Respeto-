from django.contrib import admin
from .models import StoreSettings, Customer, Invoice, InvoiceItem


@admin.register(StoreSettings)
class StoreSettingsAdmin(admin.ModelAdmin):
    list_display = ['store_name', 'vip_threshold_amount', 'vip_discount_percentage']


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['customer_id', 'name', 'phone_number', 'is_vip', 'total_spent', 'created_at']
    list_filter = ['is_vip', 'created_at']
    search_fields = ['customer_id', 'name', 'phone_number']
    readonly_fields = ['customer_id']


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'customer', 'date', 'total', 'created_at']
    list_filter = ['date', 'created_at']
    search_fields = ['invoice_number', 'customer__name']
    readonly_fields = ['invoice_number']
    inlines = [InvoiceItemInline]
