# -*- coding: utf-8 -*-
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from django.shortcuts import get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect
from django.utils import timezone
from django.db import transaction


from .models import Customer, SalesOrder, SalesOrderLine, Picking, PickingLine, Packing, PackingLine, Shipping, Carrier
from django.conf import settings
from django.contrib.auth import get_user_model




# Customer Views
class CustomerListView(LoginRequiredMixin, ListView):
    model = Customer
    template_name = 'orders/customer_list.html'
    context_object_name = 'customers'
    paginate_by = 20

    def get_queryset(self):
        queryset = Customer.objects.filter(is_active=True)
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(code__icontains=search) | 
                Q(name__icontains=search) |
                Q(email__icontains=search)
            )
        return queryset


class CustomerDetailView(LoginRequiredMixin, DetailView):
    model = Customer
    template_name = 'orders/customer_detail.html'
    context_object_name = 'customer'


class CustomerCreateView(LoginRequiredMixin, CreateView):
    model = Customer
    template_name = 'orders/customer_form.html'
    fields = ['code', 'name', 'contact_name', 'email', 'phone', 'address', 'city', 'tax_id', 'is_active', 'credit_limit']
    success_url = reverse_lazy('orders:customer_list')

    def form_valid(self, form):
        messages.success(self.request, 'Cliente creado exitosamente.')
        return super().form_valid(form)


class CustomerUpdateView(LoginRequiredMixin, UpdateView):
    model = Customer
    template_name = 'orders/customer_form.html'
    fields = ['code', 'name', 'contact_name', 'email', 'phone', 'address', 'city', 'tax_id', 'is_active', 'credit_limit']
    success_url = reverse_lazy('orders:customer_list')

    def form_valid(self, form):
        messages.success(self.request, 'Cliente actualizado exitosamente.')
        return super().form_valid(form)


class CustomerDeleteView(LoginRequiredMixin, DeleteView):
    model = Customer
    template_name = 'orders/customer_confirm_delete.html'
    success_url = reverse_lazy('orders:customer_list')

    def form_valid(self, form):
        messages.success(self.request, 'Cliente eliminado exitosamente.')
        return super().form_valid(form)


# Sales Order Views
class SalesOrderListView(LoginRequiredMixin, ListView):
    model = SalesOrder
    template_name = 'orders/sales_order_list.html'
    context_object_name = 'sales_orders'
    paginate_by = 20

    def get_queryset(self):
        queryset = SalesOrder.objects.select_related('customer', 'created_by')
        
        search = self.request.GET.get('search')
        status = self.request.GET.get('status')
        
        if search:
            queryset = queryset.filter(order_number__icontains=search)
        if status:
            queryset = queryset.filter(status=status)
            
        return queryset


class SalesOrderDetailView(LoginRequiredMixin, DetailView):
    model = SalesOrder
    template_name = 'orders/sales_order_detail.html'
    context_object_name = 'sales_order'


class SalesOrderCreateView(LoginRequiredMixin, CreateView):
    model = SalesOrder
    template_name = 'orders/sales_order_form.html'
    fields = ['order_number', 'customer', 'order_date', 'expected_ship_date', 'notes', 'shipping_address']
    success_url = reverse_lazy('orders:sales_order_list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Orden de venta creada exitosamente.')
        return super().form_valid(form)


class SalesOrderUpdateView(LoginRequiredMixin, UpdateView):
    model = SalesOrder
    template_name = 'orders/sales_order_form.html'
    fields = ['order_number', 'customer', 'order_date', 'expected_ship_date', 'status', 'notes', 'shipping_address']
    success_url = reverse_lazy('orders:sales_order_list')

    def form_valid(self, form):
        messages.success(self.request, 'Orden de venta actualizada exitosamente.')
        return super().form_valid(form)


class SalesOrderDeleteView(LoginRequiredMixin, DeleteView):
    model = SalesOrder
    template_name = 'orders/sales_order_confirm_delete.html'
    success_url = reverse_lazy('orders:sales_order_list')

    def form_valid(self, form):
        messages.success(self.request, 'Orden de venta eliminada exitosamente.')
        return super().form_valid(form)


class SalesOrderConfirmView(LoginRequiredMixin, UpdateView):
    model = SalesOrder
    template_name = 'orders/sales_order_confirm.html'
    fields = ['status']
    
    def get_success_url(self):
        return reverse('orders:sales_order_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        """Confirma la orden y crea automáticamente el Picking"""
        order = self.object
        
        # Validar que la orden tenga líneas de pedido
        if not order.lines.exists():
            messages.error(self.request, 'La orden debe tener al menos una línea de pedido.')
            return self.form_invalid(form)
        
        # Validar que haya líneas con cantidad > 0
        if order.lines.filter(quantity__gt=0).count() == 0:
            messages.error(self.request, 'La orden debe tener productos con cantidad mayor a 0.')
            return self.form_invalid(form)
        
        # =============================================
        # VALIDAR STOCK DISPONIBLE (Prevenir Overselling)
        # =============================================
        from inventory.models import Stock
        from django.db.models import Sum
        
        insufficient_items = []
        for line in order.lines.filter(quantity__gt=0):
            # Obtener stock total disponible en todos los warehouses
            total_stock = Stock.objects.filter(
                product=line.product
            ).aggregate(total=Sum('quantity'))['total'] or 0
            
            if total_stock < line.quantity:
                insufficient_items.append(
                    f"{line.product.name}: disponible {total_stock}, requerido {line.quantity}"
                )
        
        if insufficient_items:
            messages.error(
                self.request,
                f'Stock insuficiente para los siguientes productos:\n' + '\n'.join(insufficient_items)
            )
            return self.form_invalid(form)
        
        # Usar transacción atómica
        with transaction.atomic():
            # Confirmar la orden
            form.instance.status = 'confirmed'
            order = form.save()
            
            # Auto-crear Picking si no existe
            if not order.pickings.exists():
                from locations.models import Warehouse
                # Usar el primer warehouse disponible o el del cliente
                warehouse = Warehouse.objects.filter(is_active=True).first()
                
                if warehouse:
                    # Generar número de picking único
                    picking_number = f"PK-{order.order_number}"
                    picking = Picking.objects.create(
                        picking_number=picking_number,
                        sales_order=order,
                        warehouse=warehouse,
                        status='pending'
                    )
                    
                    # Crear líneas de picking basadas en las líneas de la orden
                    for line in order.lines.all():
                        PickingLine.objects.create(
                            picking=picking,
                            sales_order_line=line,
                            product=line.product,
                            quantity_to_pick=line.quantity,
                            quantity_picked=0,
                            status='pending'
                        )
                    
                    messages.success(self.request, f'Orden confirmada. Picking {picking_number} creado automáticamente.')
                else:
                    messages.warning(self.request, 'Orden confirmada. No hay almacenes disponibles para crear Picking.')
            else:
                messages.success(self.request, 'Orden de venta confirmada.')
        
        return super().form_valid(form)


# Picking Views
class PickingListView(LoginRequiredMixin, ListView):
    model = Picking
    template_name = 'orders/picking_list.html'
    context_object_name = 'pickings'
    paginate_by = 20

    def get_queryset(self):
        queryset = Picking.objects.select_related('sales_order', 'warehouse', 'assigned_to')
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class PickingCreateView(LoginRequiredMixin, CreateView):
    model = Picking
    template_name = 'orders/picking_form.html'
    fields = ['picking_number', 'sales_order', 'warehouse']
    success_url = reverse_lazy('orders:picking_list')

    def form_valid(self, form):
        messages.success(self.request, 'Picking creado exitosamente.')
        return super().form_valid(form)


class PickingDetailView(LoginRequiredMixin, DetailView):
    model = Picking
    template_name = 'orders/picking_detail.html'
    context_object_name = 'picking'


class PickingStartView(LoginRequiredMixin, UpdateView):
    model = Picking
    template_name = 'orders/picking_start.html'
    fields = ['status', 'assigned_to']
    
    def get_success_url(self):
        return reverse('orders:picking_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Usuarios elegibles para asignar picking
        # (por ahora, todos los usuarios activos que tengan alguna pertenencia a warehouse)
        UserModel = get_user_model()

        context['pick_users'] = (
            UserModel.objects.filter(is_active=True, groups__name='warehouse')
            .distinct()
            .order_by('username')
        )
        return context

    def form_valid(self, form):
        picking = self.object

        
        # Validar transición de estado: solo pending -> in_progress
        if picking.status != 'pending':
            messages.error(self.request, f'No se puede iniciar un picking que está en estado "{picking.get_status_display()}".')
            return self.form_invalid(form)
        
        form.instance.status = 'in_progress'
        form.instance.started_at = timezone.now()
        
        # Actualizar estado de la orden
        picking.sales_order.status = 'picking'
        picking.sales_order.save()
        
        messages.success(self.request, 'Picking iniciado.')
        return super().form_valid(form)


class PickingCompleteView(LoginRequiredMixin, UpdateView):
    model = Picking
    template_name = 'orders/picking_complete.html'
    fields = ['status', 'notes']
    
    def get_success_url(self):
        return reverse('orders:picking_list')

    def form_valid(self, form):
        picking = self.object
        
        # Validar que todas las líneas estén pickeadas
        lines_not_picked = picking.lines.exclude(status='picked').count()
        if lines_not_picked > 0:
            messages.warning(self.request, f'Hay {lines_not_picked} líneas sin pickear completamente.')
        
        # Completar el picking
        form.instance.status = 'completed'
        form.instance.completed_at = timezone.now()
        picking = form.save()
        
        # =============================================
        # AUTO-CREAR PACKING AL COMPLETAR PICKING
        # =============================================
        sales_order = picking.sales_order
        
        # Verificar si ya existe un packing para este picking
        if not sales_order.packings.exists():
            from locations.models import Warehouse
            
            # Usar el mismo warehouse del picking
            warehouse = picking.warehouse
            
            # Generar número de packing único
            packing_number = f"PKG-{sales_order.order_number}"
            packing = Packing.objects.create(
                packing_number=packing_number,
                sales_order=sales_order,
                picking=picking,
                warehouse=warehouse,
                status='pending'
            )
            
            # Crear líneas de packing basadas en las líneas del picking
            for line in picking.lines.filter(status='picked'):
                PackingLine.objects.create(
                    packing=packing,
                    product=line.product,
                    quantity=line.quantity_picked
                )
            
            # Notificar al usuario
            messages.success(self.request, f'Picking completado. Packing {packing_number} creado automáticamente.')
            
            # Crear notificación
            self.create_notification(
                user=self.request.user,
                notification_type='packing_ready',
                title='Packing Listo',
                message=f'El packing {packing_number} está listo para procesar.',
                link=reverse('orders:packing_detail', kwargs={'pk': packing.pk})
            )
        else:
            messages.success(self.request, 'Picking completado.')
        
        # Actualizar estado de la orden de venta
        sales_order.status = 'packing'
        sales_order.save()
        
        return super().form_valid(form)
    
    def create_notification(self, user, notification_type, title, message, link=''):
        """Helper para crear notificaciones"""
        from security.models import Notification
        Notification.objects.create(
            user=user,
            notification_type=notification_type,
            priority='medium',
            title=title,
            message=message,
            link=link
        )


# Packing Views
class PackingListView(LoginRequiredMixin, ListView):
    model = Packing
    template_name = 'orders/packing_list.html'
    context_object_name = 'packings'
    paginate_by = 20

    def get_queryset(self):
        queryset = Packing.objects.select_related('sales_order', 'warehouse', 'assigned_to')
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class PackingCreateView(LoginRequiredMixin, CreateView):
    model = Packing
    template_name = 'orders/packing_form.html'
    fields = ['packing_number', 'sales_order', 'warehouse']
    success_url = reverse_lazy('orders:packing_list')

    def form_valid(self, form):
        messages.success(self.request, 'Packing creado exitosamente.')
        return super().form_valid(form)


class PackingDetailView(LoginRequiredMixin, DetailView):
    model = Packing
    template_name = 'orders/packing_detail.html'
    context_object_name = 'packing'


class PackingStartView(LoginRequiredMixin, View):
    model = Packing
    template_name = 'orders/packing_start.html'
    
    def get(self, request, *args, **kwargs):
        packing = self.get_object()
        return render(request, self.template_name, {'object': packing})
    
    def post(self, request, *args, **kwargs):
        packing = self.get_object()
        
        # Validar transición de estado: solo pending -> in_progress
        if packing.status != 'pending':
            messages.error(request, f'No se puede iniciar un packing que está en estado "{packing.get_status_display()}".')
            return redirect('orders:packing_list')
        
        packing.status = 'in_progress'
        packing.started_at = timezone.now()
        packing.save()
        
        # Actualizar estado de la orden
        packing.sales_order.status = 'packing'
        packing.sales_order.save()
        
        messages.success(request, 'Packing iniciado exitosamente.')
        return redirect('orders:packing_list')
    
    def get_object(self):
        return get_object_or_404(Packing, pk=self.kwargs['pk'])
    
    def get_success_url(self):
        return reverse('orders:packing_list')


class PackingCompleteView(LoginRequiredMixin, UpdateView):
    model = Packing
    template_name = 'orders/packing_complete.html'
    fields = ['status', 'weight', 'dimensions', 'notes']
    
    def get_success_url(self):
        return reverse('orders:packing_list')

    def form_valid(self, form):
        packing = self.object
        
        # Completar el packing
        form.instance.status = 'completed'
        form.instance.completed_at = timezone.now()
        packing = form.save()
        
        # =============================================
        # AUTO-CREAR SHIPPING AL COMPLETAR PACKING
        # =============================================
        sales_order = packing.sales_order
        
        # Verificar si ya existe un shipping para este packing
        if not sales_order.shippings.exists():
            # Usar el mismo warehouse del packing
            warehouse = packing.warehouse
            
            # Generar número de shipping único
            shipping_number = f"SH-{sales_order.order_number}"
            shipping = Shipping.objects.create(
                shipping_number=shipping_number,
                sales_order=sales_order,
                packing=packing,
                warehouse=warehouse,
                status='pending',
                shipping_address=sales_order.shipping_address or sales_order.customer.address,
                recipient_name=sales_order.customer.name,
                recipient_phone=sales_order.customer.phone
            )
            
            # Notificar al usuario
            messages.success(self.request, f'Packing completado. Shipping {shipping_number} creado automáticamente.')
            
            # Crear notificación
            self.create_notification(
                user=self.request.user,
                notification_type='shipping_ready',
                title='Envío Listo',
                message=f'El envío {shipping_number} está listo para procesar.',
                link=reverse('orders:shipping_detail', kwargs={'pk': shipping.pk})
            )
        else:
            messages.success(self.request, 'Packing completado.')
        
        # Actualizar estado de la orden de venta
        sales_order.status = 'shipped'
        sales_order.save()
        
        return super().form_valid(form)
    
    def create_notification(self, user, notification_type, title, message, link=''):
        """Helper para crear notificaciones"""
        from security.models import Notification
        Notification.objects.create(
            user=user,
            notification_type=notification_type,
            priority='medium',
            title=title,
            message=message,
            link=link
        )


# Shipping Views
class ShippingListView(LoginRequiredMixin, ListView):
    model = Shipping
    template_name = 'orders/shipping_list.html'
    context_object_name = 'shippings'
    paginate_by = 20

    def get_queryset(self):
        queryset = Shipping.objects.select_related('sales_order', 'warehouse', 'carrier')
        status = self.request.GET.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class ShippingCreateView(LoginRequiredMixin, CreateView):
    model = Shipping
    template_name = 'orders/shipping_form.html'
    fields = ['shipping_number', 'sales_order', 'packing', 'warehouse', 'carrier', 'tracking_number', 'shipping_address', 'recipient_name', 'recipient_phone', 'notes']
    success_url = reverse_lazy('orders:shipping_list')

    def form_valid(self, form):
        messages.success(self.request, 'Envío creado exitosamente.')
        return super().form_valid(form)


class ShippingDetailView(LoginRequiredMixin, DetailView):
    model = Shipping
    template_name = 'orders/shipping_detail.html'
    context_object_name = 'shipping'


class ShippingUpdateView(LoginRequiredMixin, UpdateView):
    model = Shipping
    template_name = 'orders/shipping_form.html'
    fields = ['shipping_number', 'sales_order', 'packing', 'warehouse', 'carrier', 'tracking_number', 'status', 'shipping_address', 'recipient_name', 'recipient_phone', 'notes']
    success_url = reverse_lazy('orders:shipping_list')

    def form_valid(self, form):
        messages.success(self.request, 'Envío actualizado exitosamente.')
        return super().form_valid(form)


class ShippingDeliverView(LoginRequiredMixin, UpdateView):
    model = Shipping
    template_name = 'orders/shipping_deliver.html'
    fields = ['status', 'delivery_date', 'notes']
    
    def get_success_url(self):
        return reverse('orders:shipping_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        shipping = self.object
        
        # Marcar como entregado
        form.instance.status = 'delivered'
        form.instance.delivery_date = timezone.now().date()
        shipping = form.save()
        
        # =============================================
        # ACTUALIZAR ESTADO DE LA ORDEN A ENTREGADA
        # =============================================
        sales_order = shipping.sales_order
        sales_order.status = 'delivered'
        sales_order.save()
        
        # Crear notificación
        self.create_notification(
            user=self.request.user,
            notification_type='order_delivered',
            title='Orden Entregada',
            message=f'La orden {sales_order.order_number} ha sido entregada.',
            link=reverse('orders:sales_order_detail', kwargs={'pk': sales_order.pk})
        )
        
        messages.success(self.request, 'Envío marcado como entregado.')
        return super().form_valid(form)
    
    def create_notification(self, user, notification_type, title, message, link=''):
        """Helper para crear notificaciones"""
        from security.models import Notification
        Notification.objects.create(
            user=user,
            notification_type=notification_type,
            priority='medium',
            title=title,
            message=message,
            link=link
        )


# Carrier Views
class CarrierListView(LoginRequiredMixin, ListView):
    model = Carrier
    template_name = 'orders/carrier_list.html'
    context_object_name = 'carriers'

    def get_queryset(self):
        queryset = Carrier.objects.filter(is_active=True)
        return queryset


class CarrierCreateView(LoginRequiredMixin, CreateView):
    model = Carrier
    template_name = 'orders/carrier_form.html'
    fields = ['name', 'code', 'contact_name', 'phone', 'email', 'is_active']
    success_url = reverse_lazy('orders:carrier_list')

    def form_valid(self, form):
        messages.success(self.request, 'Transportista creado exitosamente.')
        return super().form_valid(form)


class CarrierUpdateView(LoginRequiredMixin, UpdateView):
    model = Carrier
    template_name = 'orders/carrier_form.html'
    fields = ['name', 'code', 'contact_name', 'phone', 'email', 'is_active']
    success_url = reverse_lazy('orders:carrier_list')

    def form_valid(self, form):
        messages.success(self.request, 'Transportista actualizado exitosamente.')
        return super().form_valid(form)

