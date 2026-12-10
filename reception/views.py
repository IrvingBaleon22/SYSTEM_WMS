# -*- coding: utf-8 -*-
from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect
from django.utils import timezone
from datetime import datetime
from .models import Supplier, PurchaseOrder, PurchaseOrderLine, Reception, ReceptionLine, QualityCheck


# Supplier Views
class SupplierListView(LoginRequiredMixin, ListView):
    model = Supplier
    template_name = 'reception/supplier_list.html'
    context_object_name = 'suppliers'
    paginate_by = 20

    def get_queryset(self):
        queryset = Supplier.objects.filter(is_active=True)
        search = self.request.GET.get('search')
        if search:
            queryset = queryset.filter(
                Q(code__icontains=search) | 
                Q(name__icontains=search) |
                Q(email__icontains=search)
            )
        return queryset


class SupplierDetailView(LoginRequiredMixin, DetailView):
    model = Supplier
    template_name = 'reception/supplier_detail.html'
    context_object_name = 'supplier'


class SupplierCreateView(LoginRequiredMixin, CreateView):
    model = Supplier
    template_name = 'reception/supplier_form.html'
    fields = ['code', 'name', 'contact_name', 'email', 'phone', 'address', 'is_active']
    success_url = reverse_lazy('reception:supplier_list')

    def form_valid(self, form):
        messages.success(self.request, 'Proveedor creado exitosamente.')
        return super().form_valid(form)


class SupplierUpdateView(LoginRequiredMixin, UpdateView):
    model = Supplier
    template_name = 'reception/supplier_form.html'
    fields = ['code', 'name', 'contact_name', 'email', 'phone', 'address', 'is_active']
    success_url = reverse_lazy('reception:supplier_list')

    def form_valid(self, form):
        messages.success(self.request, 'Proveedor actualizado exitosamente.')
        return super().form_valid(form)


class SupplierDeleteView(LoginRequiredMixin, DeleteView):
    model = Supplier
    template_name = 'reception/supplier_confirm_delete.html'
    success_url = reverse_lazy('reception:supplier_list')

    def form_valid(self, form):
        messages.success(self.request, 'Proveedor eliminado exitosamente.')
        return super().form_valid(form)


# Purchase Order Views
class PurchaseOrderListView(LoginRequiredMixin, ListView):
    model = PurchaseOrder
    template_name = 'reception/purchase_order_list.html'
    context_object_name = 'purchase_orders'
    paginate_by = 20

    def get_queryset(self):
        queryset = PurchaseOrder.objects.select_related('supplier', 'created_by')
        
        search = self.request.GET.get('search')
        status = self.request.GET.get('status')
        supplier = self.request.GET.get('supplier')
        
        if search:
            queryset = queryset.filter(order_number__icontains=search)
        if status:
            queryset = queryset.filter(status=status)
        if supplier:
            queryset = queryset.filter(supplier_id=supplier)
            
        return queryset


class PurchaseOrderDetailView(LoginRequiredMixin, DetailView):
    model = PurchaseOrder
    template_name = 'reception/purchase_order_detail.html'
    context_object_name = 'purchase_order'


class PurchaseOrderCreateView(LoginRequiredMixin, CreateView):
    model = PurchaseOrder
    template_name = 'reception/purchase_order_form.html'
    fields = ['order_number', 'supplier', 'expected_date', 'notes']
    success_url = reverse_lazy('reception:purchase_order_list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Orden de compra creada exitosamente.')
        return super().form_valid(form)


class PurchaseOrderUpdateView(LoginRequiredMixin, UpdateView):
    model = PurchaseOrder
    template_name = 'reception/purchase_order_form.html'
    fields = ['order_number', 'supplier', 'expected_date', 'status', 'notes']
    success_url = reverse_lazy('reception:purchase_order_list')

    def form_valid(self, form):
        messages.success(self.request, 'Orden de compra actualizada exitosamente.')
        return super().form_valid(form)


class PurchaseOrderDeleteView(LoginRequiredMixin, DeleteView):
    model = PurchaseOrder
    template_name = 'reception/purchase_order_confirm_delete.html'
    success_url = reverse_lazy('reception:purchase_order_list')

    def form_valid(self, form):
        messages.success(self.request, 'Orden de compra eliminada exitosamente.')
        return super().form_valid(form)


class PurchaseOrderConfirmView(LoginRequiredMixin, UpdateView):
    model = PurchaseOrder
    template_name = 'reception/purchase_order_confirm.html'
    fields = ['status']
    
    def get_success_url(self):
        return reverse('reception:purchase_order_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.status = 'confirmed'
        messages.success(self.request, 'Orden de compra confirmada.')
        return super().form_valid(form)


# Reception Views
class ReceptionListView(LoginRequiredMixin, ListView):
    model = Reception
    template_name = 'reception/reception_list.html'
    context_object_name = 'receptions'
    paginate_by = 20

    def get_queryset(self):
        queryset = Reception.objects.select_related('supplier', 'warehouse', 'received_by')
        
        search = self.request.GET.get('search')
        status = self.request.GET.get('status')
        warehouse = self.request.GET.get('warehouse')
        
        if search:
            queryset = queryset.filter(reception_number__icontains=search)
        if status:
            queryset = queryset.filter(status=status)
        if warehouse:
            queryset = queryset.filter(warehouse_id=warehouse)
            
        return queryset


class ReceptionDetailView(LoginRequiredMixin, DetailView):
    model = Reception
    template_name = 'reception/reception_detail.html'
    context_object_name = 'reception'


class ReceptionCreateView(LoginRequiredMixin, CreateView):
    model = Reception
    template_name = 'reception/reception_form.html'
    fields = ['reception_number', 'purchase_order', 'supplier', 'warehouse', 'expected_date', 'notes']
    success_url = reverse_lazy('reception:reception_list')

    def form_valid(self, form):
        messages.success(self.request, 'Recepción creada exitosamente.')
        return super().form_valid(form)


class ReceptionUpdateView(LoginRequiredMixin, UpdateView):
    model = Reception
    template_name = 'reception/reception_form.html'
    fields = ['reception_number', 'purchase_order', 'supplier', 'warehouse', 'expected_date', 'status', 'notes']
    success_url = reverse_lazy('reception:reception_list')

    def form_valid(self, form):
        messages.success(self.request, 'Recepción actualizada exitosamente.')
        return super().form_valid(form)


class ReceptionStartView(LoginRequiredMixin, UpdateView):
    model = Reception
    template_name = 'reception/reception_start.html'
    fields = ['status']
    
    def get_success_url(self):
        return reverse('reception:reception_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.status = 'in_progress'
        form.instance.actual_date = timezone.now()
        form.instance.received_by = self.request.user
        messages.success(self.request, 'Recepción iniciada.')
        return super().form_valid(form)


class ReceptionCompleteView(LoginRequiredMixin, UpdateView):
    model = Reception
    template_name = 'reception/reception_complete.html'
    fields = ['status', 'notes']
    
    def get_success_url(self):
        return reverse('reception:reception_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        form.instance.status = 'completed'
        messages.success(self.request, 'Recepción completada.')
        return super().form_valid(form)


class ReceptionScanView(LoginRequiredMixin, DetailView):
    model = Reception
    template_name = 'reception/reception_scan.html'
    context_object_name = 'reception'


# Quality Check Views
class QualityCheckListView(LoginRequiredMixin, ListView):
    model = QualityCheck
    template_name = 'reception/quality_check_list.html'
    context_object_name = 'quality_checks'
    paginate_by = 20

    def get_queryset(self):
        queryset = QualityCheck.objects.select_related('reception_line', 'checked_by')
        
        result = self.request.GET.get('result')
        if result:
            queryset = queryset.filter(result=result)
            
        return queryset


class QualityCheckCreateView(LoginRequiredMixin, CreateView):
    model = QualityCheck
    template_name = 'reception/quality_check_form.html'
    fields = ['reception_line', 'check_type', 'result', 'quantity_checked', 'notes']
    success_url = reverse_lazy('reception:quality_check_list')

    def form_valid(self, form):
        form.instance.checked_by = self.request.user
        messages.success(self.request, 'Control de calidad registrado.')
        return super().form_valid(form)

