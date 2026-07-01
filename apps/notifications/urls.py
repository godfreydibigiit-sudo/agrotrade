"""URL configuration for Notifications app."""

from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    # Notification list
    path('', views.NotificationListView.as_view(), name='notification_list'),
    path('center/', views.NotificationCenterView.as_view(), name='notification_center'),
    
    # Notification actions
    path('<int:pk>/read/', views.MarkNotificationReadView.as_view(), name='mark_read'),
    path('<int:pk>/delete/', views.DeleteNotificationView.as_view(), name='delete_notification'),
    
    # Bulk actions
    path('mark-all-read/', views.MarkAllReadView.as_view(), name='mark_all_read'),
    path('delete-all-read/', views.DeleteAllReadView.as_view(), name='delete_all_read'),
    
    # API endpoints
    path('api/unread-count/', views.UnreadCountAPIView.as_view(), name='unread_count_api'),
]