from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    # Home and auth
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard and main pages
    path('dashboard/', views.dashboard, name='dashboard'),
    path('invoice/', views.invoice_page, name='invoice'),
    path('customer-details/', views.customer_details, name='customer_details'),
    path('settings/', views.settings_page, name='settings'),
    
    # AJAX endpoints
    path('check-vip/', views.check_vip, name='check_vip'),
    path('save-invoice/', views.save_invoice, name='save_invoice'),
    path('capture-face/', views.capture_face, name='capture_face'),
    path('match-face/', views.match_face, name='match_face'),
]
