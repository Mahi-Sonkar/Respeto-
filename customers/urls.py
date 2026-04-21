from django.urls import path
from .views import customers_view, delete_customer, delete_vip, is_vip_status

urlpatterns = [
    path('', customers_view, name='customers'),
    path('delete/customer/<int:pk>/', delete_customer, name='delete_customer'),
    path('delete/vip/<int:pk>/', delete_vip, name='delete_vip'),
    path('is_vip/', is_vip_status, name='is_vip_status'),
]
