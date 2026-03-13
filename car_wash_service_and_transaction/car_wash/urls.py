from django.urls import path
from . import views

urlpatterns = [
    path('', views.main, name='main'),
    path('customer/', views.customer_list, name='customer_list'),
    path('customer/add/', views.add_customer, name='add_customer'),
    path('customer/details/<int:id>', views.details, name='details'),

    path('service/', views.service_list, name='service_list'),
    path('service/new/', views.service_new, name='service_new'),
    path('service/<int:pk>/edit/', views.service_edit, name='service_edit'),

    path('transactions/', views.transaction_list, name='transaction_list'),
    path('transactions/new/', views.transaction_new, name='transaction_new'),
    path('transactions/<int:pk>/', views.transaction_detail, name='transaction_detail'),
    path('transactions/<int:pk>/status/', views.transaction_update_status, name='transaction_update_status'),
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    path('portal/', views.portal_home, name='portal_home'),
    path('portal/register/', views.portal_register, name='portal_register'),
    path('portal/login/', views.portal_login, name='portal_login'),
    path('portal/logout/', views.portal_logout, name='portal_logout'),
    path('portal/book/', views.portal_book, name='portal_book'),
]