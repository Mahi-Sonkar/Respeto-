import json
from django.db import models
from django.utils import timezone
from django.utils.html import format_html
from customers.models import Customer
from settingsapp.models import StoreSettings

class Invoice(models.Model):
    customer = models.ForeignKey(
        Customer, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='invoices'
    )
    customer_name = models.CharField('Customer Name', max_length=200)
    phone = models.CharField('Phone', max_length=20)
    date = models.DateTimeField('Date', default=timezone.now)
    items_json = models.TextField('Items (JSON)')
    total = models.DecimalField(
        'Subtotal', 
        max_digits=12, 
        decimal_places=2,
        help_text='Total before discount'
    )
    discount = models.DecimalField(
        'Discount', 
        max_digits=12, 
        decimal_places=2, 
        default=0,
        help_text='Discount amount'
    )
    final_total = models.DecimalField(
        'Final Total', 
        max_digits=12, 
        decimal_places=2,
        help_text='Total after discount'
    )
    is_vip_applied = models.BooleanField(
        'VIP Discount Applied', 
        default=False,
        help_text='Whether VIP discount was applied'
    )
    created_at = models.DateTimeField('Created At', auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField('Updated At', auto_now=True, null=True, blank=True)

    class Meta:
        ordering = ['-date', '-id']
        verbose_name = 'Invoice'
        verbose_name_plural = 'Invoices'

    def __str__(self):
        return f"INV-{self.id:06d}"

    def get_items(self):
        """Parse items from JSON and return as Python list"""
        try:
            return json.loads(self.items_json)
        except (TypeError, json.JSONDecodeError):
            return []

    def calculate_totals(self):
        """Calculate and update invoice totals"""
        items = self.get_items()
        self.total = sum(
            float(item.get('qty', 0)) * float(item.get('price', 0))
            for item in items
        )
        
        # Apply VIP discount if applicable
        if self.is_vip_applied:
            settings = StoreSettings.get_solo()
            discount_percent = float(settings.vip_discount_percent)
            self.discount = (self.total * discount_percent) / 100
        else:
            self.discount = 0
            
        self.final_total = self.total - self.discount
        self.save(update_fields=['total', 'discount', 'final_total', 'updated_at'])
        return self.final_total

    def get_vip_status_display(self):
        """Return HTML for VIP status display"""
        if self.is_vip_applied:
            return format_html(
                '<span class="badge bg-success">VIP Applied ({:.0f}%)</span>',
                (self.discount / self.total * 100) if self.total > 0 else 0
            )
        return format_html('<span class="badge bg-secondary">Regular</span>')
    
    get_vip_status_display.short_description = 'VIP Status'
    get_vip_status_display.admin_order_field = 'is_vip_applied'

    def save(self, *args, **kwargs):
        # Auto-calculate totals before saving
        if not self.pk or 'update_fields' not in kwargs:
            self.calculate_totals()
        super().save(*args, **kwargs)
