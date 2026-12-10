# -*- coding: utf-8 -*-
from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _


class Role(models.Model):
    """
    Roles predefinidos para el sistema WMS.
    Define qué operaciones puede realizar cada usuario.
    """
    ROLE_TYPES = [
        ('admin', 'Administrador'),
        ('manager', 'Gerente'),
        ('warehouse_operator', 'Operario de Almacén'),
        ('receptionist', 'Recepcionista'),
        ('salesman', 'Vendedor'),
        ('viewer', 'Visualizador'),
    ]

    name = models.CharField(max_length=50, choices=ROLE_TYPES, unique=True)
    description = models.TextField(blank=True)
    permissions = models.JSONField(default=dict, verbose_name='Permisos')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'
        ordering = ['name']

    def __str__(self):
        return self.get_name_display()

    @classmethod
    def get_default_permissions(cls):
        """Retorna los permisos por defecto para cada rol"""
        return {
            'admin': {
                'inventory': ['create', 'read', 'update', 'delete'],
                'orders': ['create', 'read', 'update', 'delete'],
                'reception': ['create', 'read', 'update', 'delete'],
                'reports': ['create', 'read', 'update', 'delete'],
                'settings': ['create', 'read', 'update', 'delete'],
                'users': ['create', 'read', 'update', 'delete'],
            },
            'manager': {
                'inventory': ['create', 'read', 'update', 'delete'],
                'orders': ['create', 'read', 'update', 'delete'],
                'reception': ['create', 'read', 'update', 'delete'],
                'reports': ['create', 'read'],
                'users': ['read'],
            },
            'warehouse_operator': {
                'inventory': ['read', 'update'],
                'orders': ['read', 'update'],
                'picking': ['read', 'create', 'update'],
                'packing': ['read', 'create', 'update'],
                'shipping': ['read', 'create', 'update'],
            },
            'receptionist': {
                'reception': ['create', 'read', 'update'],
                'inventory': ['read'],
            },
            'salesman': {
                'orders': ['create', 'read', 'update'],
                'customers': ['create', 'read', 'update'],
                'inventory': ['read'],
            },
            'viewer': {
                'inventory': ['read'],
                'orders': ['read'],
                'reception': ['read'],
                'reports': ['read'],
            },
        }

    def has_permission(self, module, action):
        """Verifica si el rol tiene un permiso específico"""
        return self.permissions.get(module, []).contains(action) if isinstance(self.permissions.get(module, []), list) else action in self.permissions.get(module, [])


class UserRole(models.Model):
    """Asociación de usuarios con roles"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_roles')
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='roles_assigned')

    class Meta:
        verbose_name = 'Rol de Usuario'
        verbose_name_plural = 'Roles de Usuarios'
        unique_together = ['user', 'role']

    def __str__(self):
        return f"{self.user.username} - {self.role.get_name_display()}"


class AuditLog(models.Model):
    """
    Log de auditoría para trazabilidad completa del sistema.
    Registra todas las acciones realizadas por los usuarios.
    """
    ACTION_TYPES = [
        ('create', 'Crear'),
        ('read', 'Leer'),
        ('update', 'Actualizar'),
        ('delete', 'Eliminar'),
        ('login', 'Iniciar sesión'),
        ('logout', 'Cerrar sesión'),
        ('confirm', 'Confirmar'),
        ('cancel', 'Cancelar'),
        ('print', 'Imprimir'),
        ('export', 'Exportar'),
    ]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    entity = models.CharField(max_length=50, verbose_name='Entidad')
    entity_id = models.PositiveIntegerField(verbose_name='ID de Entidad')
    changes = models.JSONField(default=dict, verbose_name='Cambios', blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Log de Auditoría'
        verbose_name_plural = 'Logs de Auditoría'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['entity', 'entity_id']),
            models.Index(fields=['user', 'action']),
        ]

    def __str__(self):
        return f"{self.get_action_display()} - {self.entity} #{self.entity_id} por {self.user}"

    @classmethod
    def log(cls, user, action, entity, entity_id, changes=None, description='', request=None):
        """Método helper para crear logs fácilmente"""
        ip_address = None
        user_agent = ''
        
        if request:
            x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
            if x_forwarded_for:
                ip_address = x_forwarded_for.split(',')[0]
            else:
                ip_address = request.META.get('REMOTE_ADDR')
            user_agent = request.META.get('HTTP_USER_AGENT', '')[:500]

        return cls.objects.create(
            user=user,
            action=action,
            entity=entity,
            entity_id=entity_id,
            changes=changes or {},
            description=description,
            ip_address=ip_address,
            user_agent=user_agent,
        )


class Notification(models.Model):
    """
    Sistema de notificaciones para alertas y actualizaciones.
    """
    NOTIFICATION_TYPES = [
        ('stock_low', 'Stock Bajo'),
        ('order_confirmed', 'Orden Confirmada'),
        ('picking_ready', 'Picking Listo'),
        ('packing_ready', 'Packing Listo'),
        ('shipping_ready', 'Envío Listo'),
        ('order_delivered', 'Orden Entregada'),
        ('reception_arrived', 'Recepción Llegó'),
        ('system', 'Sistema'),
    ]

    PRIORITY_LEVELS = [
        ('low', 'Baja'),
        ('medium', 'Media'),
        ('high', 'Alta'),
        ('urgent', 'Urgente'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    priority = models.CharField(max_length=10, choices=PRIORITY_LEVELS, default='medium')
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=200, blank=True)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Notificación'
        verbose_name_plural = 'Notificaciones'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['user', 'is_read']),
        ]

    def __str__(self):
        return f"{self.title} - {self.user.username}"

    def mark_as_read(self):
        """Marca la notificación como leída"""
        from django.utils import timezone
        self.is_read = True
        self.read_at = timezone.now()
        self.save()


class UserSettings(models.Model):
    """Configuraciones personalizadas por usuario"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='settings')
    
    # Configuración General
    timezone = models.CharField(max_length=50, default='America/Lima')
    language = models.CharField(max_length=10, default='es')
    currency = models.CharField(max_length=10, default='PEN')
    
    # Notificaciones
    notify_email = models.BooleanField(default=True)
    notify_low_stock = models.BooleanField(default=True)
    notify_orders = models.BooleanField(default=True)
    notify_receptions = models.BooleanField(default=False)
    
    # Apariencia
    theme = models.CharField(max_length=20, default='light')  # light, dark, auto
    interface_density = models.CharField(max_length=20, default='comfortable')  # comfortable, compact
    
    # Seguridad
    two_factor_enabled = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Configuración de Usuario'
        verbose_name_plural = 'Configuraciones de Usuarios'

    def __str__(self):
        return f"Configuración de {self.user.username}"
    
    @classmethod
    def get_for_user(cls, user):
        """Obtiene o crea la configuración del usuario"""
        obj, created = cls.objects.get_or_create(user=user)
        return obj

