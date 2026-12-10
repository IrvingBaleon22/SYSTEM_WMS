# -*- coding: utf-8 -*-
"""
Signals para auditoría automática y notificaciones del sistema WMS.
"""
from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from django.contrib.auth.models import User

from inventory.models import StockMovement, Product, Stock
from orders.models import SalesOrder, Picking, Packing, Shipping
from .models import AuditLog, Notification


# ============================================================
# AUDIT LOG SIGNALS
# ============================================================

@receiver(post_save, sender=StockMovement)
def log_stock_movement(sender, instance, created, **kwargs):
    """Registra movimientos de stock en el log de auditoría"""
    if created:
        AuditLog.log(
            user=instance.user,
            action='create',
            entity='StockMovement',
            entity_id=instance.id,
            changes={
                'product': str(instance.product),
                'movement_type': instance.movement_type,
                'quantity': str(instance.quantity),
                'from_location': str(instance.from_location) if instance.from_location else None,
                'to_location': str(instance.to_location) if instance.to_location else None,
            },
            description=f"Movimiento de {instance.get_movement_type_display()}: {instance.quantity} unidades de {instance.product.name}"
        )


@receiver(post_save, sender=SalesOrder)
def log_sales_order(sender, instance, created, **kwargs):
    """Registra órdenes de venta en el log de auditoría"""
    changes = {}
    if not created:
        # Capturar cambios para actualizaciones
        for field in ['status', 'order_number', 'customer', 'total_amount']:
            if hasattr(instance, '_original_' + field):
                changes[field] = getattr(instance, '_original_' + field)

    AuditLog.log(
        user=instance.created_by,
        action='create' if created else 'update',
        entity='SalesOrder',
        entity_id=instance.id,
        changes=changes,
        description=f"Orden de venta {instance.order_number} - Estado: {instance.get_status_display()}"
    )


@receiver(post_save, sender=Picking)
def log_picking(sender, instance, created, **kwargs):
    """Registra operaciones de picking en el log de auditoría"""
    if created:
        AuditLog.log(
            user=instance.assigned_to,
            action='create',
            entity='Picking',
            entity_id=instance.id,
            description=f"Picking {instance.picking_number} creado para orden {instance.sales_order.order_number}"
        )


@receiver(post_save, sender=Packing)
def log_packing(sender, instance, created, **kwargs):
    """Registra operaciones de packing en el log de auditoría"""
    if created:
        AuditLog.log(
            user=instance.assigned_to,
            action='create',
            entity='Packing',
            entity_id=instance.id,
            description=f"Packing {instance.packing_number} creado para orden {instance.sales_order.order_number}"
        )


@receiver(post_save, sender=Shipping)
def log_shipping(sender, instance, created, **kwargs):
    """Registra envíos en el log de auditoría"""
    if created:
        AuditLog.log(
            user=None,
            action='create',
            entity='Shipping',
            entity_id=instance.id,
            description=f"Envío {instance.shipping_number} creado para orden {instance.sales_order.order_number}"
        )


@receiver(post_save, sender=Product)
def log_product_changes(sender, instance, created, **kwargs):
    """Registra cambios en productos"""
    # user set by views (set as private attribute before save)
    user = getattr(instance, '_wms_changed_by', None)

    AuditLog.log(
        user=user,
        action='create' if created else 'update',
        entity='Product',
        entity_id=instance.id,
        description=f"Producto {instance.sku} - {instance.name} {'creado' if created else 'actualizado'}"
    )

    # Notification for "nuevo producto" / "producto actualizado"
    notification_message = (
        f"El producto {instance.sku} - {instance.name} ha sido "
        f"{'creado' if created else 'actualizado'}."
    )

    if user:
        Notification.objects.get_or_create(
            user=user,
            notification_type='system',
            title='Nuevo producto' if created else 'Producto actualizado',
            message=notification_message,
            link=f'/inventory/products/{instance.id}/',
        )



# ============================================================
# NOTIFICATION SIGNALS
# ============================================================

@receiver(post_save, sender=StockMovement)
def check_low_stock(sender, instance, created, **kwargs):
    """Verifica stock bajo después de movimientos de salida"""
    if created and instance.movement_type == 'out':
        product = instance.product
        current_stock = product.current_stock
        
        if current_stock <= product.reorder_point and current_stock > 0:
            # Notificar stock bajo
            users = User.objects.filter(groups__name='warehouse').exclude(is_active=False)
            for user in users:
                Notification.objects.get_or_create(
                    user=user,
                    notification_type='stock_low',
                    title=f'Stock Bajo: {product.name}',
                    message=f'El producto {product.sku} tiene stock bajo. Stock actual: {current_stock}, Punto de reorden: {product.reorder_point}',
                    link=f'/inventory/product/{product.pk}/'
                )


@receiver(post_save, sender=SalesOrder)
def notify_order_status_change(sender, instance, created, **kwargs):
    """Notifica cambios de estado en órdenes de venta"""
    if not created and instance.status:
        # Notificar al usuario que creó la orden
        if instance.created_by:
            status_messages = {
                'confirmed': f'Orden {instance.order_number} ha sido confirmada',
                'processing': f'Orden {instance.order_number} está siendo procesada',
                'picking': f'Orden {instance.order_number} está en picking',
                'packing': f'Orden {instance.order_number} está en packing',
                'shipped': f'Orden {instance.order_number} ha sido enviada',
                'delivered': f'Orden {instance.order_number} ha sido entregada',
                'cancelled': f'Orden {instance.order_number} ha sido cancelada',
            }
            
            if instance.status in status_messages:
                Notification.objects.get_or_create(
                    user=instance.created_by,
                    notification_type='order_confirmed',
                    title=f'Orden {instance.order_number}',
                    message=status_messages[instance.status],
                    link=f'/orders/sales_order/{instance.pk}/'
                )


@receiver(post_save, sender=Picking)
def notify_picking_completion(sender, instance, created, **kwargs):
    """Notifica cuando un picking se completa"""
    if not created and instance.status == 'completed':
        # Notificar al responsable del warehouse
        users = User.objects.filter(groups__name='warehouse').exclude(is_active=False)
        for user in users:
            Notification.objects.get_or_create(
                user=user,
                notification_type='picking_ready',
                title=f'Picking Completado: {instance.picking_number}',
                message=f'El picking para la orden {instance.sales_order.order_number} ha sido completado',
                link=f'/orders/picking/{instance.pk}/'
            )


@receiver(post_save, sender=Packing)
def notify_packing_completion(sender, instance, created, **kwargs):
    """Notifica cuando un packing se completa"""
    if not created and instance.status == 'completed':
        users = User.objects.filter(groups__name='warehouse').exclude(is_active=False)
        for user in users:
            Notification.objects.get_or_create(
                user=user,
                notification_type='packing_ready',
                title=f'Packing Completado: {instance.packing_number}',
                message=f'El packing para la orden {instance.sales_order.order_number} ha sido completado',
                link=f'/orders/packing/{instance.pk}/'
            )

