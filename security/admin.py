# -*- coding: utf-8 -*-
from django.contrib import admin
from .models import Role, UserRole, AuditLog, Notification


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'is_active', 'created_at']
    list_filter = ['is_active', 'name']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'assigned_at', 'assigned_by']
    list_filter = ['role', 'assigned_at']
    search_fields = ['user__username', 'role__name']
    raw_id_fields = ['user', 'role', 'assigned_by']


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['action', 'entity', 'entity_id', 'user', 'created_at']
    list_filter = ['action', 'entity', 'created_at']
    search_fields = ['user__username', 'entity', 'description']
    readonly_fields = ['user', 'action', 'entity', 'entity_id', 'changes', 'ip_address', 'user_agent', 'description', 'created_at']
    
    fieldsets = (
        ('Información Principal', {
            'fields': ('user', 'action', 'entity', 'entity_id', 'description')
        }),
        ('Metadatos', {
            'fields': ('changes', 'ip_address', 'user_agent', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'notification_type', 'priority', 'is_read', 'created_at']
    list_filter = ['notification_type', 'priority', 'is_read', 'created_at']
    search_fields = ['title', 'message', 'user__username']
    raw_id_fields = ['user']
    
    def mark_as_read(self, request, queryset):
        from django.utils import timezone
        queryset.update(is_read=True, read_at=timezone.now())
    mark_as_read.short_description = 'Marcar como leídas'
    
    actions = ['mark_as_read']

