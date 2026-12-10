# -*- coding: utf-8 -*-
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import ListView, DetailView, View, UpdateView, TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.db.models import Q
from django.urls import reverse_lazy
from datetime import datetime, timedelta
from django import forms

from .models import AuditLog, Notification, Role
from django.contrib.auth.models import User


class AuditLogListView(LoginRequiredMixin, ListView):
    """Vista para listar logs de auditoría"""
    model = AuditLog
    template_name = 'security/audit_log_list.html'
    context_object_name = 'logs'
    paginate_by = 50

    def get_queryset(self):
        queryset = AuditLog.objects.select_related('user')
        
        # Filtros
        action = self.request.GET.get('action')
        entity = self.request.GET.get('entity')
        user_id = self.request.GET.get('user')
        date_from = self.request.GET.get('date_from')
        date_to = self.request.GET.get('date_to')
        search = self.request.GET.get('search')
        
        if action:
            queryset = queryset.filter(action=action)
        if entity:
            queryset = queryset.filter(entity=entity)
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        if date_from:
            queryset = queryset.filter(created_at__date__gte=date_from)
        if date_to:
            queryset = queryset.filter(created_at__date__lte=date_to)
        if search:
            queryset = queryset.filter(
                Q(description__icontains=search) |
                Q(user__username__icontains=search) |
                Q(entity__icontains=search)
            )
            
        return queryset


class AuditLogDetailView(LoginRequiredMixin, DetailView):
    """Vista de detalle de un log de auditoría"""
    model = AuditLog
    template_name = 'security/audit_log_detail.html'
    context_object_name = 'log'


class NotificationListView(LoginRequiredMixin, ListView):
    """Vista para listar notificaciones del usuario"""
    model = Notification
    template_name = 'security/notification_list.html'
    context_object_name = 'notifications'
    paginate_by = 20

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['unread_count'] = Notification.objects.filter(
            user=self.request.user, 
            is_read=False
        ).count()
        return context


class NotificationMarkReadView(LoginRequiredMixin, View):
    """Marca una notificación como leída"""
    
    def post(self, request, *args, **kwargs):
        notification_id = request.POST.get('notification_id')
        notification = get_object_or_404(
            Notification, 
            id=notification_id, 
            user=request.user
        )
        notification.mark_as_read()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
        
        messages.success(request, 'Notificación marcada como leída')
        return redirect('security:notification_list')


class NotificationMarkAllReadView(LoginRequiredMixin, View):
    """Marca todas las notificaciones como leídas"""
    
    def post(self, request, *args, **kwargs):
        Notification.objects.filter(
            user=request.user, 
            is_read=False
        ).update(
            is_read=True,
            read_at=timezone.now()
        )
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True})
        
        messages.success(request, 'Todas las notificaciones marcadas como leídas')
        return redirect('security:notification_list')


class NotificationBadgeView(LoginRequiredMixin, View):
    """Retorna el conteo de notificaciones no leídas (para AJAX)"""
    
    def get(self, request, *args, **kwargs):
        count = Notification.objects.filter(
            user=request.user, 
            is_read=False
        ).count()
        
        return JsonResponse({'unread_count': count})


class DashboardNotificationsView(LoginRequiredMixin, View):
    """Retorna las notificaciones recientes para el dashboard"""
    
    def get(self, request, *args, **kwargs):
        notifications = Notification.objects.filter(
            user=request.user
        )[:10]
        
        data = [{
            'id': n.id,
            'title': n.title,
            'message': n.message,
            'notification_type': n.notification_type,
            'priority': n.priority,
            'is_read': n.is_read,
            'link': n.link,
            'created_at': n.created_at.strftime('%Y-%m-%d %H:%M'),
        } for n in notifications]
        
        return JsonResponse({'notifications': data})


# ============================================================
# VISTAS PARA ADMINISTRACIÓN DE ROLES
# ============================================================

class RoleListView(LoginRequiredMixin, ListView):
    """Lista de roles disponibles"""
    model = Role
    template_name = 'security/role_list.html'
    context_object_name = 'roles'

    def get_queryset(self):
        return Role.objects.filter(is_active=True)


class RoleCreateView(LoginRequiredMixin, View):
    """Crea roles por defecto en la base de datos"""
    
    def get(self, request, *args, **kwargs):
        # Crear roles por defecto
        default_permissions = Role.get_default_permissions()
        
        created_count = 0
        for role_name, permissions in default_permissions.items():
            role, created = Role.objects.get_or_create(
                name=role_name,
                defaults={
                    'description': f'Rol de {role_name.replace("_", " ").title()}',
                    'permissions': permissions,
                }
            )
            if created:
                created_count += 1
        
        messages.success(request, f'Se crearon {created_count} roles por defecto')
        return redirect('security:role_list')


# ============================================================
# VISTAS DE PERFIL Y CONFIGURACIÓN
# ============================================================

class UserProfileView(LoginRequiredMixin, TemplateView):
    """Vista para mostrar el perfil del usuario"""
    template_name = 'security/user_profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.request.user
        # Obtener notificaciones no leídas
        context['unread_notifications'] = Notification.objects.filter(
            user=self.request.user,
            is_read=False
        ).count()
        return context


class UserProfileUpdateView(LoginRequiredMixin, UpdateView):
    """Vista para actualizar el perfil del usuario"""
    model = User
    template_name = 'security/user_profile_form.html'
    fields = ['first_name', 'last_name', 'email']
    success_url = reverse_lazy('security:user_profile')

    def get_object(self):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Perfil actualizado exitosamente.')
        return super().form_valid(form)


class UserSettingsView(LoginRequiredMixin, TemplateView):
    """Vista para la configuración del usuario"""
    template_name = 'security/user_settings.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user'] = self.request.user
        # Obtener configuración del usuario
        from .models import UserSettings
        context['settings'] = UserSettings.get_for_user(self.request.user)
        return context


class UserSettingsUpdateView(LoginRequiredMixin, View):
    """Vista para actualizar la configuración del usuario"""
    
    def post(self, request, *args, **kwargs):
        from .models import UserSettings
        
        # Obtener o crear configuración
        user_settings = UserSettings.get_for_user(request.user)
        
        # Actualizar configuración general
        user_settings.timezone = request.POST.get('timezone', 'America/Lima')
        user_settings.language = request.POST.get('language', 'es')
        user_settings.currency = request.POST.get('currency', 'PEN')
        
        # Actualizar notificaciones
        user_settings.notify_email = request.POST.get('notify_email') == 'on'
        user_settings.notify_low_stock = request.POST.get('notify_low_stock') == 'on'
        user_settings.notify_orders = request.POST.get('notify_orders') == 'on'
        user_settings.notify_receptions = request.POST.get('notify_receptions') == 'on'
        
        # Actualizar apariencia
        user_settings.theme = request.POST.get('theme', 'light')
        user_settings.interface_density = request.POST.get('interface_density', 'comfortable')
        
        # Actualizar seguridad
        user_settings.two_factor_enabled = request.POST.get('two_factor_enabled') == 'on'
        
        user_settings.save()
        
        messages.success(request, 'Configuración guardada exitosamente.')
        return redirect('security:user_settings')

