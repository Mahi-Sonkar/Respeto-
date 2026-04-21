from django.db import models
from django.utils import timezone
from django.utils.html import format_html
from django.core.exceptions import ValidationError
import uuid
from datetime import timedelta

class Customer(models.Model):
    name = models.CharField('Full Name', max_length=200)
    phone = models.CharField('Phone Number', max_length=20, unique=True,
                           help_text='Format: 10-15 digits')
    email = models.EmailField('Email', blank=True, null=True)
    address = models.TextField('Address', blank=True, null=True)
    created_at = models.DateTimeField('Created At', auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField('Updated At', auto_now=True, null=True, blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Customer'
        verbose_name_plural = 'Customers'

    def __str__(self):
        return f"{self.name} ({self.phone})"
    
    @property
    def is_vip(self):
        """Check if customer is currently a VIP member"""
        return hasattr(self, 'vip') and self.vip.is_active
    
    def get_vip_status_display(self):
        """Return HTML for VIP status display"""
        if self.is_vip:
            return format_html(
                '<span class="badge bg-success">VIP Member</span> (Expires: {})',
                self.vip.expires_at.strftime('%b %d, %Y')
            )
        return format_html('<span class="badge bg-secondary">Regular Customer</span>')
    
    def make_vip(self, duration_days=365, commit=True):
        """Make customer a VIP member
        
        Args:
            duration_days (int): Number of days for VIP membership
            commit (bool): Whether to save the changes to database
            
        Returns:
            VIPCustomer: The created or updated VIP membership
        """
        from django.utils import timezone
        
        now = timezone.now()
        expires_at = now + timedelta(days=duration_days)
        
        if hasattr(self, 'vip'):
            # Extend existing VIP
            vip = self.vip
            if vip.expires_at > now:
                # Add to existing expiration
                expires_at = vip.expires_at + timedelta(days=duration_days)
            vip.activated_at = now
            vip.expires_at = expires_at
        else:
            # Create new VIP
            vip = VIPCustomer(
                customer=self,
                activated_at=now,
                expires_at=expires_at
            )
        
        if commit:
            vip.save()
        return vip
    
    def revoke_vip(self, commit=True):
        """Revoke VIP status from customer
        
        Args:
            commit (bool): Whether to save the changes to database
            
        Returns:
            bool: True if VIP was revoked, False if not a VIP
        """
        if hasattr(self, 'vip'):
            if commit:
                self.vip.delete()
            return True
        return False
    
    def clean(self):
        # Validate phone number format
        if not self.phone.isdigit() or len(self.phone) < 10 or len(self.phone) > 15:
            raise ValidationError({
                'phone': 'Phone number must be 10-15 digits.'
            })


class VIPCustomer(models.Model):
    customer = models.OneToOneField(
        Customer,
        on_delete=models.CASCADE,
        related_name='vip',
        verbose_name='Customer',
        primary_key=True
    )
    vip_id = models.UUIDField(
        'VIP ID',
        default=uuid.uuid4,
        unique=True,
        editable=False
    )
    activated_at = models.DateTimeField(
        'Activated At',
        default=timezone.now,
        help_text='When the VIP membership was activated'
    )
    expires_at = models.DateTimeField(
        'Expires At',
        help_text='When the VIP membership expires'
    )
    notes = models.TextField(
        'Notes',
        blank=True,
        null=True,
        help_text='Any additional notes about this VIP membership'
    )
    created_at = models.DateTimeField('Created At', auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField('Updated At', auto_now=True, null=True, blank=True)

    class Meta:
        ordering = ['-activated_at']
        verbose_name = 'VIP Customer'
        verbose_name_plural = 'VIP Customers'

    def __str__(self):
        return f"VIP-{self.vip_id} ({self.customer.phone})"
    
    @property
    def is_active(self):
        """Check if VIP status is currently active"""
        return self.expires_at > timezone.now()
    
    @property
    def days_remaining(self):
        """Number of days until VIP expires"""
        delta = self.expires_at - timezone.now()
        return max(0, delta.days)
    
    @property
    def membership_duration(self):
        """Total duration of VIP membership in days"""
        return (self.expires_at - self.activated_at).days
    
    def extend(self, days=365, commit=True):
        """Extend VIP membership by specified number of days
        
        Args:
            days (int): Number of days to extend the membership
            commit (bool): Whether to save the changes to database
            
        Returns:
            datetime: New expiration date
        """
        self.expires_at += timedelta(days=days)
        if commit:
            self.save()
        return self.expires_at
    
    def save(self, *args, **kwargs):
        # Ensure expires_at is after activated_at
        if self.expires_at <= self.activated_at:
            self.expires_at = self.activated_at + timedelta(days=365)
        super().save(*args, **kwargs)
    
    def clean(self):
        if self.expires_at <= self.activated_at:
            raise ValidationError({
                'expires_at': 'Expiration date must be after activation date.'
            })
