"""
Views for report generation and display.

Includes:
- Dashboard summary
- Sales reports
- Purchase reports
- Inventory reports
- Transaction history
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, redirect
from django.views.generic import TemplateView, View
from django.utils.decorators import method_decorator
from django.http import HttpResponse

from apps.core.mixins import FarmerRequiredMixin, BusinessOwnerRequiredMixin
from apps.reports.services import ReportService
from apps.reports.utils import get_date_range


class DashboardSummaryView(LoginRequiredMixin, TemplateView):
    """
    Redirect to role-specific dashboard with summary statistics.
    This view is used as a generic dashboard entry point.
    """
    
    def get(self, request, *args, **kwargs):
        if request.user.is_farmer:
            return redirect('reports:farmer_summary')
        elif request.user.is_business_owner:
            return redirect('reports:business_summary')
        return redirect('core:home')


class FarmerSummaryView(FarmerRequiredMixin, TemplateView):
    """Farmer's report summary dashboard."""
    template_name = 'reports/farmer_summary.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['summary'] = ReportService.get_dashboard_summary(self.request.user)
        context['sales_report'] = ReportService.get_sales_report(
            self.request.user, period='this_month'
        )
        context['purchase_report'] = ReportService.get_purchase_report(
            self.request.user, period='this_month'
        )
        context['farmer_report'] = ReportService.get_farmer_report(self.request.user)
        context['page_title'] = 'Dashboard Summary'
        return context


class BusinessSummaryView(BusinessOwnerRequiredMixin, TemplateView):
    """Business owner's report summary dashboard."""
    template_name = 'reports/business_summary.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['summary'] = ReportService.get_dashboard_summary(self.request.user)
        context['sales_report'] = ReportService.get_sales_report(
            self.request.user, period='this_month'
        )
        context['purchase_report'] = ReportService.get_purchase_report(
            self.request.user, period='this_month'
        )
        context['inventory_report'] = ReportService.get_inventory_report(self.request.user)
        context['page_title'] = 'Dashboard Summary'
        return context


class SalesReportView(LoginRequiredMixin, TemplateView):
    """Detailed sales report with date filtering."""
    template_name = 'reports/sales_report.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get date parameters
        period = self.request.GET.get('period', 'this_month')
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        
        context['report'] = ReportService.get_sales_report(
            self.request.user,
            start_date=start_date,
            end_date=end_date,
            period=period,
        )
        context['period'] = period
        context['page_title'] = 'Sales Report'
        return context


class PurchaseReportView(LoginRequiredMixin, TemplateView):
    """Detailed purchase report with date filtering."""
    template_name = 'reports/purchase_report.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        period = self.request.GET.get('period', 'this_month')
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        
        context['report'] = ReportService.get_purchase_report(
            self.request.user,
            start_date=start_date,
            end_date=end_date,
            period=period,
        )
        context['period'] = period
        context['page_title'] = 'Purchase Report'
        return context


class InventoryReportView(BusinessOwnerRequiredMixin, TemplateView):
    """Inventory report for business owners."""
    template_name = 'reports/inventory_report.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['report'] = ReportService.get_inventory_report(self.request.user)
        context['page_title'] = 'Inventory Report'
        return context


class HarvestReportView(FarmerRequiredMixin, TemplateView):
    """Harvest and farming report for farmers."""
    template_name = 'reports/harvest_report.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['report'] = ReportService.get_farmer_report(self.request.user)
        context['page_title'] = 'Farming Report'
        return context


class TransactionHistoryView(LoginRequiredMixin, TemplateView):
    """Detailed transaction history."""
    template_name = 'reports/transaction_history.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        start_date = self.request.GET.get('start_date')
        end_date = self.request.GET.get('end_date')
        
        context['transactions'] = ReportService.get_transaction_history(
            self.request.user,
            start_date=start_date,
            end_date=end_date,
        )
        context['page_title'] = 'Transaction History'
        context['start_date'] = start_date
        context['end_date'] = end_date
        return context


class ExportReportView(LoginRequiredMixin, View):
    """
    Export report data as CSV.
    """
    
    def get(self, request, report_type):
        import csv
        
        # Create HTTP response with CSV content
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{report_type}_report.csv"'
        
        writer = csv.writer(response)
        
        if report_type == 'sales':
            writer.writerow(['Order Number', 'Date', 'Buyer', 'Amount', 'Status'])
            
            orders = ReportService.get_transaction_history(request.user, limit=1000)
            for order in orders:
                if order.seller == request.user:
                    writer.writerow([
                        order.order_number,
                        order.created_at.date(),
                        order.buyer.get_full_name(),
                        order.total_amount,
                        order.get_status_display(),
                    ])
        
        elif report_type == 'purchases':
            writer.writerow(['Order Number', 'Date', 'Seller', 'Amount', 'Status'])
            
            orders = ReportService.get_transaction_history(request.user, limit=1000)
            for order in orders:
                if order.buyer == request.user:
                    writer.writerow([
                        order.order_number,
                        order.created_at.date(),
                        order.seller.get_full_name(),
                        order.total_amount,
                        order.get_status_display(),
                    ])
        
        return response