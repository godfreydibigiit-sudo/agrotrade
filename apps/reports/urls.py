"""URL configuration for Reports app."""

from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    # Dashboard Summary
    path('', views.DashboardSummaryView.as_view(), name='dashboard'),
    path('farmer/', views.FarmerSummaryView.as_view(), name='farmer_summary'),
    path('business/', views.BusinessSummaryView.as_view(), name='business_summary'),
    
    # Detailed Reports
    path('sales/', views.SalesReportView.as_view(), name='sales_report'),
    path('purchases/', views.PurchaseReportView.as_view(), name='purchase_report'),
    path('inventory/', views.InventoryReportView.as_view(), name='inventory_report'),
    path('harvest/', views.HarvestReportView.as_view(), name='harvest_report'),
    
    # Transaction History
    path('transactions/', views.TransactionHistoryView.as_view(), name='transaction_history'),
    
    # Export
    path('export/<str:report_type>/', views.ExportReportView.as_view(), name='export_report'),
]