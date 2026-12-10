# -*- coding: utf-8 -*-
from django.urls import path
from . import views

app_name = 'security'

urlpatterns = [
    # Audit Log
    path('audit/', views.AuditLogListView.as_view(), name='audit_log_list'),
    path('audit/<int:pk>/', views.AuditLogDetailView.as_view(), name='audit_log_detail'),
    
    # Notifications
    path('notifications/', views.NotificationListView.as_view(), name='notification_list'),
    path('notifications/mark-read/', views.NotificationMarkReadView.as_view(), name='notification_mark_read'),
    path('notifications/mark-all-read/', views.NotificationMarkAllReadView.as_view(), name='notification_mark_all_read'),
    path('notifications/badge/', views.NotificationBadgeView.as_view(), name='notification_badge'),
    path('notifications/dashboard/', views.DashboardNotificationsView.as_view(), name='notifications_dashboard'),
    
    # Roles
    path('roles/', views.RoleListView.as_view(), name='role_list'),
    path('roles/create-defaults/', views.RoleCreateView.as_view(), name='role_create_defaults'),
    
    # User Profile and Settings
    path('profile/', views.UserProfileView.as_view(), name='user_profile'),
    path('profile/edit/', views.UserProfileUpdateView.as_view(), name='user_profile_edit'),
    path('settings/', views.UserSettingsView.as_view(), name='user_settings'),
    path('settings/update/', views.UserSettingsUpdateView.as_view(), name='user_settings_update'),
]

