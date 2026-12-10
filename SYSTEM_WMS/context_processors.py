# -*- coding: utf-8 -*-
"""
Context processors for WMS application.
"""
from security.models import Notification


def notifications(request):
    """
    Agrega el conteo de notificaciones no leídas al contexto global.
    """
    if request.user.is_authenticated:
        unread_count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()
        
        # Obtener las últimas 5 notificaciones no leídas
        recent_notifications = Notification.objects.filter(
            user=request.user,
            is_read=False
        )[:5]
        
        return {
            'unread_notifications_count': unread_count,
            'recent_notifications': recent_notifications,
        }
    return {
        'unread_notifications_count': 0,
        'recent_notifications': [],
    }
