from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class StoreSettings(models.Model):
    store_name = models.CharField(max_length=200, default='My Store')
    store_logo = models.ImageField(upload_to='store_logos/', null=True, blank=True)
    vip_threshold_amount = models.DecimalField(max_digits=10, decimal_places=2, default=10000.00)
    vip_discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=10.00)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Store Setting'
        verbose_name_plural = 'Store Settings'

    def __str__(self):
        return self.store_name

    @classmethod
    def get_settings(cls):
        settings, created = cls.objects.get_or_create(pk=1)
        return settings


class Customer(models.Model):
    customer_id = models.CharField(max_length=50, unique=True, editable=False)
    name = models.CharField(max_length=200)
    phone_number = models.CharField(max_length=15, unique=True)
    is_vip = models.BooleanField(default=False)
    total_spent = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    face_encoding = models.TextField(null=True, blank=True)  # Store face encoding as text
    face_image = models.ImageField(upload_to='customer_faces/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.phone_number}"

    def save(self, *args, **kwargs):
        if not self.customer_id:
            # Generate customer ID
            if self.is_vip:
                prefix = 'VIP'
                last_vip = Customer.objects.filter(customer_id__startswith='VIP').order_by('-customer_id').first()
                if last_vip and last_vip.customer_id:
                    last_num = int(last_vip.customer_id.replace('VIP', ''))
                    new_num = last_num + 1
                else:
                    new_num = 1
                self.customer_id = f'{prefix}{new_num:05d}'
            else:
                prefix = 'CUS'
                last_cus = Customer.objects.filter(customer_id__startswith='CUS').order_by('-customer_id').first()
                if last_cus and last_cus.customer_id:
                    last_num = int(last_cus.customer_id.replace('CUS', ''))
                    new_num = last_num + 1
                else:
                    new_num = 1
                self.customer_id = f'{prefix}{new_num:05d}'
        super().save(*args, **kwargs)


class Invoice(models.Model):
    invoice_number = models.CharField(max_length=50, unique=True, editable=False)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='invoices')
    date = models.DateField(default=timezone.now)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    discount_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.invoice_number} - {self.customer.name}"

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            # Generate invoice number
            last_invoice = Invoice.objects.order_by('-invoice_number').first()
            if last_invoice and last_invoice.invoice_number:
                last_num = int(last_invoice.invoice_number.replace('INV', ''))
                new_num = last_num + 1
            else:
                new_num = 1
            self.invoice_number = f'INV{new_num:06d}'
        super().save(*args, **kwargs)


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    item_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.item_name} - {self.quantity} x {self.price}"

    def save(self, *args, **kwargs):
        self.total = self.quantity * self.price
        super().save(*args, **kwargs)
