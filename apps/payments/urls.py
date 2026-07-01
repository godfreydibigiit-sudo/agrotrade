"""URL configuration for Payments app."""

from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    # Payment listing
    path('', views.PaymentListView.as_view(), name='payment_list'),
    
    # Payment detail
    path('<int:pk>/', views.PaymentDetailView.as_view(), name='payment_detail'),
    
    # Process payment
    path('process/<str:order_number>/', views.ProcessPaymentView.as_view(), name='process_payment'),
    
    # Retry payment
    path('<int:pk>/retry/', views.RetryPaymentView.as_view(), name='retry_payment'),
]