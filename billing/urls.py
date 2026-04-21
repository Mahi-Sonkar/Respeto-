from django.urls import path
from . import views

app_name = 'billing'

urlpatterns = [
    path('', views.invoice_view, name='invoice'),
    path('invoice/', views.invoice_view, name='invoice_page'),
    path('check-vip-status/', views.check_vip_status, name='check_vip_status'),
    path('check_face_vip/', views.check_face_vip, name='check_face_vip'),
    path('success/<int:invoice_id>/', views.invoice_success, name='invoice_success'),
]
