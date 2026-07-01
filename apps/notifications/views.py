"""
Views for notification management.

Includes:
- Notification list with filtering
- Mark as read (single and bulk)
- Delete notifications
- AJAX endpoints for real-time updates
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, View
from django.utils.decorators import method_decorator

from apps.notifications.models import Notification
from apps.notifications.services import NotificationService


class NotificationListView(LoginRequiredMixin, ListView):
    """
    Display all notifications for the current user.
    Supports filtering by read/unread status.
    """
    model = Notification
    template_name = 'notifications/notification_list.html'
    context_object_name = 'notifications'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Notification.objects.filter(
            recipient=self.request.user
        ).select_related(
            'related_order', 'related_payment'
        ).order_by('-created_at')
        
        # Filter by read status
        filter_type = self.request.GET.get('filter', 'all')
        if filter_type == 'unread':
            queryset = queryset.filter(is_read=False)
        elif filter_type == 'read':
            queryset = queryset.filter(is_read=True)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_type'] = self.request.GET.get('filter', 'all')
        context['unread_count'] = NotificationService.get_unread_count(self.request.user)
        context['total_count'] = Notification.objects.filter(recipient=self.request.user).count()
        context['page_title'] = 'Notifications'
        return context


class MarkNotificationReadView(LoginRequiredMixin, View):
    """
    Mark a single notification as read.
    Supports both GET redirect and POST AJAX.
    """
    
    def get(self, request, pk):
        notification = get_object_or_404(
            Notification,
            pk=pk,
            recipient=request.user
        )
        
        notification.mark_as_read()
        
        # Redirect to the notification's action URL
        if notification.action_url:
            return redirect(notification.action_url)
        
        if notification.related_order:
            return redirect('orders:order_detail', order_number=notification.related_order.order_number)
        
        if notification.related_payment:
            return redirect('payments:payment_detail', pk=notification.related_payment.pk)
        
        return redirect('notifications:notification_list')
    
    def post(self, request, pk):
        """AJAX endpoint for marking notification as read."""
        notification = get_object_or_404(
            Notification,
            pk=pk,
            recipient=request.user
        )
        
        notification.mark_as_read()
        
        return JsonResponse({
            'success': True,
            'unread_count': NotificationService.get_unread_count(request.user),
        })


class MarkAllReadView(LoginRequiredMixin, View):
    """Mark all notifications as read."""
    
    def post(self, request):
        count = NotificationService.mark_all_as_read(request.user)
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'count': count,
                'message': f'{count} notifications marked as read.',
            })
        
        messages.success(request, f'{count} notifications marked as read.')
        return redirect('notifications:notification_list')


class DeleteNotificationView(LoginRequiredMixin, View):
    """Delete a single notification."""
    
    def post(self, request, pk):
        notification = get_object_or_404(
            Notification,
            pk=pk,
            recipient=request.user
        )
        
        notification.delete()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': 'Notification deleted.',
                'unread_count': NotificationService.get_unread_count(request.user),
            })
        
        messages.success(request, 'Notification deleted.')
        return redirect('notifications:notification_list')


class DeleteAllReadView(LoginRequiredMixin, View):
    """Delete all read notifications."""
    
    def post(self, request):
        count = NotificationService.delete_all_read(request.user)
        
        messages.success(request, f'{count} read notifications deleted.')
        return redirect('notifications:notification_list')


class UnreadCountAPIView(LoginRequiredMixin, View):
    """
    AJAX endpoint to get unread notification count.
    Used for real-time notification badge updates.
    """
    
    def get(self, request):
        count = NotificationService.get_unread_count(request.user)
        
        # Get latest 5 unread notifications for dropdown
        recent = NotificationService.get_recent_notifications(request.user, 5)
        
        notifications_data = []
        for notification in recent:
            notifications_data.append({
                'id': notification.pk,
                'title': notification.title,
                'message': notification.message[:100] + '...' if len(notification.message) > 100 else notification.message,
                'type': notification.notification_type,
                'icon': notification.icon_class,
                'time_ago': notification.time_ago,
                'is_read': notification.is_read,
                'url': notification.get_absolute_url(),
            })
        
        return JsonResponse({
            'unread_count': count,
            'recent_notifications': notifications_data,
        })


class NotificationCenterView(LoginRequiredMixin, View):
    """
    Notification center with tabs for all/unread/read.
    """
    
    def get(self, request):
        active_tab = request.GET.get('tab', 'all')
        
        notifications = Notification.objects.filter(
            recipient=request.user
        ).select_related(
            'related_order', 'related_payment'
        ).order_by('-created_at')
        
        if active_tab == 'unread':
            notifications = notifications.filter(is_read=False)
        elif active_tab == 'read':
            notifications = notifications.filter(is_read=True)
        
        # Group by date for better display
        from itertools import groupby
        from django.utils import timezone
        
        grouped_notifications = []
        for date, group in groupby(notifications, lambda n: n.created_at.date()):
            grouped_notifications.append({
                'date': date,
                'notifications': list(group),
            })
        
        return render(request, 'notifications/notification_center.html', {
            'grouped_notifications': grouped_notifications,
            'active_tab': active_tab,
            'unread_count': NotificationService.get_unread_count(request.user),
            'total_count': notifications.count(),
            'page_title': 'Notification Center',
        })