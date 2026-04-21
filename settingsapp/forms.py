from django import forms
from .models import StoreSettings

class StoreSettingsForm(forms.ModelForm):
    class Meta:
        model = StoreSettings
        fields = ['store_name', 'store_logo', 'vip_threshold_amount', 'vip_discount_percent']
