from django.db import models
from django.utils.translation import gettext_lazy as _

class StoreSettings(models.Model):
    # Store Information
    store_name = models.CharField(
        _('Store Name'), 
        max_length=200, 
        default='RESPETO Store',
        help_text=_('Name of your store')
    )
    store_logo = models.ImageField(
        _('Store Logo'),
        upload_to='store/logos/',
        blank=True,
        null=True,
        help_text=_('Upload your store logo (recommended size: 200x50px)')
    )
    # Simplified to match existing database
    
    # VIP Settings
    # VIP system always enabled in this simplified model
    vip_threshold_amount = models.DecimalField(
        _('VIP Threshold Amount (₹)'),
        max_digits=12,
        decimal_places=2,
        default=10000,
        help_text=_('Minimum purchase amount to qualify for VIP status')
    )
    vip_discount_percent = models.DecimalField(
        _('VIP Discount (%)'),
        max_digits=5,
        decimal_places=2,
        default=10.00,
        help_text=_('Discount percentage for VIP customers')
    )
    # VIP duration handled in views (default 365 days)
    
    # Invoice Settings
    # Invoice settings omitted
    
    # UI Settings
    # UI settings omitted
    
    # Timestamps
    # Timestamps omitted

    class Meta:
        verbose_name = _('Store Settings')
        verbose_name_plural = _('Store Settings')
    
    def __str__(self):
        return _('Store Settings')
    
    @classmethod
    def get_solo(cls):
        """Get or create the singleton instance"""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
    
    @property
    def get_vip_threshold(self):
        return float(self.vip_threshold_amount)
    
    @property
    def get_vip_discount_percent(self):
        return float(self.vip_discount_percent)
    
    @property
    def get_vip_duration_days(self):
        return 365
