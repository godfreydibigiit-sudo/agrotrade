"""URL configuration for Orders app."""

from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    # Order listings
    path('', views.MyOrdersView.as_view(), name='order_list'),
    
    # Order detail
    path('<str:order_number>/', views.OrderDetailView.as_view(), name='order_detail'),
    
    # Create orders
    path('create/input/<slug:product_slug>/', views.CreateInputOrderView.as_view(), name='create_input_order'),
    path('create/output/<slug:harvest_slug>/', views.CreateOutputOrderView.as_view(), name='create_output_order'),
    
    # Order actions
    path('<str:order_number>/confirm/', views.ConfirmOrderView.as_view(), name='confirm_order'),
    path('<str:order_number>/process/', views.ProcessOrderView.as_view(), name='process_order'),
    path('<str:order_number>/deliver/', views.DeliverOrderView.as_view(), name='deliver_order'),
    path('<str:order_number>/complete/', views.CompleteOrderView.as_view(), name='complete_order'),
    path('<str:order_number>/cancel/', views.CancelOrderView.as_view(), name='cancel_order'),
]