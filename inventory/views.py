# -*- coding: utf-8 -*-
import logging

from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q
from django.db import transaction
from django.core.exceptions import ValidationError

from .models import Product, Category, Brand, Stock, StockMovement

logger = logging.getLogger(__name__)


# Products Views
class ProductListView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'inventory/product_list.html'
    context_object_name = 'products'
    paginate_by = 20

    def get_queryset(self):
        queryset = Product.objects.select_related('category', 'brand').filter(is_active=True)

        # Filtros de búsqueda
        search = self.request.GET.get('search')
        category = self.request.GET.get('category')
        brand = self.request.GET.get('brand')

        try:
            if search:
                queryset = queryset.filter(
                    Q(sku__icontains=search) |
                    Q(name__icontains=search) |
                    Q(barcode__icontains=search)
                )
            if category:
                queryset = queryset.filter(category_id=category)
            if brand:
                queryset = queryset.filter(brand_id=brand)
        except Exception:
            logger.exception('Error building Product queryset user=%s search=%s category=%s brand=%s',
                             getattr(self.request.user, 'id', None), search, category, brand)
            raise

        logger.info('ProductListView get_queryset user=%s search=%s category=%s brand=%s',
                    getattr(self.request.user, 'id', None), search, category, brand)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all().order_by('name')
        context['brands'] = Brand.objects.all().order_by('name')
        return context


class ProductDetailView(LoginRequiredMixin, DetailView):
    model = Product
    template_name = 'inventory/product_detail.html'
    context_object_name = 'product'

    def get(self, request, *args, **kwargs):
        logger.info('ProductDetailView get user=%s pk=%s', getattr(request.user, 'id', None), kwargs.get('pk'))
        return super().get(request, *args, **kwargs)


class ProductCreateView(LoginRequiredMixin, CreateView):
    model = Product
    template_name = 'inventory/product_form.html'
    fields = ['sku', 'name', 'description', 'category', 'brand', 'unit',
              'barcode', 'qr_code', 'cost_price', 'sale_price',
              'min_stock', 'max_stock', 'reorder_point', 'is_active']
    success_url = reverse_lazy('inventory:product_list')

    def form_valid(self, form):
        logger.info('ProductCreateView form_valid user=%s sku=%s',
                    getattr(self.request.user, 'id', None), form.cleaned_data.get('sku'))

        # Para que el signal pueda registrar el usuario
        self.object = form.save(commit=False)
        setattr(self.object, '_wms_changed_by', self.request.user)
        self.object.save()

        messages.success(self.request, 'Producto creado exitosamente.')
        return redirect(self.get_success_url())



class ProductUpdateView(LoginRequiredMixin, UpdateView):
    model = Product
    template_name = 'inventory/product_form.html'
    fields = ['sku', 'name', 'description', 'category', 'brand', 'unit',
              'barcode', 'qr_code', 'cost_price', 'sale_price',
              'min_stock', 'max_stock', 'reorder_point', 'is_active']

    def get_success_url(self):
        return reverse_lazy('inventory:product_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        logger.info('ProductUpdateView form_valid user=%s pk=%s',
                    getattr(self.request.user, 'id', None), getattr(self.object, 'pk', None))

        # Para que el signal pueda registrar el usuario
        self.object = form.save(commit=False)
        setattr(self.object, '_wms_changed_by', self.request.user)
        self.object.save()

        messages.success(self.request, 'Producto actualizado exitosamente.')
        return redirect(self.get_success_url())




class ProductDeleteView(LoginRequiredMixin, DeleteView):
    model = Product
    template_name = 'inventory/product_confirm_delete.html'
    success_url = reverse_lazy('inventory:product_list')

    def form_valid(self, form):
        logger.info('ProductDeleteView form_valid user=%s pk=%s',
                    getattr(self.request.user, 'id', None), getattr(self.object, 'pk', None))
        messages.success(self.request, 'Producto eliminado exitosamente.')
        return super().form_valid(form)


# Category Views
class CategoryListView(LoginRequiredMixin, ListView):
    model = Category
    template_name = 'inventory/category_list.html'
    context_object_name = 'categories'

    def get(self, request, *args, **kwargs):
        logger.info('CategoryListView get user=%s', getattr(request.user, 'id', None))
        return super().get(request, *args, **kwargs)


class CategoryCreateView(LoginRequiredMixin, CreateView):
    model = Category
    template_name = 'inventory/category_form.html'
    fields = ['name', 'description', 'parent']
    success_url = reverse_lazy('inventory:category_list')

    def form_valid(self, form):
        logger.info('CategoryCreateView form_valid user=%s name=%s',
                    getattr(self.request.user, 'id', None), form.cleaned_data.get('name'))
        messages.success(self.request, 'Categoría creada exitosamente.')
        return super().form_valid(form)


class CategoryUpdateView(LoginRequiredMixin, UpdateView):
    model = Category
    template_name = 'inventory/category_form.html'
    fields = ['name', 'description', 'parent']
    success_url = reverse_lazy('inventory:category_list')

    def form_valid(self, form):
        logger.info('CategoryUpdateView form_valid user=%s pk=%s',
                    getattr(self.request.user, 'id', None), getattr(self.object, 'pk', None))
        messages.success(self.request, 'Categoría actualizada exitosamente.')
        return super().form_valid(form)


class CategoryDeleteView(LoginRequiredMixin, DeleteView):
    model = Category
    template_name = 'inventory/category_confirm_delete.html'
    success_url = reverse_lazy('inventory:category_list')

    def form_valid(self, form):
        logger.info('CategoryDeleteView form_valid user=%s pk=%s',
                    getattr(self.request.user, 'id', None), getattr(self.object, 'pk', None))
        messages.success(self.request, 'Categoría eliminada exitosamente.')
        return super().form_valid(form)


# Brand Views
class BrandListView(LoginRequiredMixin, ListView):
    model = Brand
    template_name = 'inventory/brand_list.html'
    context_object_name = 'brands'

    def get(self, request, *args, **kwargs):
        logger.info('BrandListView get user=%s', getattr(request.user, 'id', None))
        return super().get(request, *args, **kwargs)


class BrandCreateView(LoginRequiredMixin, CreateView):
    model = Brand
    template_name = 'inventory/brand_form.html'
    fields = ['name', 'description']
    success_url = reverse_lazy('inventory:brand_list')

    def form_valid(self, form):
        logger.info('BrandCreateView form_valid user=%s name=%s',
                    getattr(self.request.user, 'id', None), form.cleaned_data.get('name'))
        messages.success(self.request, 'Marca creada exitosamente.')
        return super().form_valid(form)


class BrandUpdateView(LoginRequiredMixin, UpdateView):
    model = Brand
    template_name = 'inventory/brand_form.html'
    fields = ['name', 'description']
    success_url = reverse_lazy('inventory:brand_list')

    def form_valid(self, form):
        logger.info('BrandUpdateView form_valid user=%s pk=%s',
                    getattr(self.request.user, 'id', None), getattr(self.object, 'pk', None))
        messages.success(self.request, 'Marca actualizada exitosamente.')
        return super().form_valid(form)


class BrandDeleteView(LoginRequiredMixin, DeleteView):
    model = Brand
    template_name = 'inventory/brand_confirm_delete.html'
    success_url = reverse_lazy('inventory:brand_list')

    def form_valid(self, form):
        logger.info('BrandDeleteView form_valid user=%s pk=%s',
                    getattr(self.request.user, 'id', None), getattr(self.object, 'pk', None))
        messages.success(self.request, 'Marca eliminada exitosamente.')
        return super().form_valid(form)


# Stock Views
class StockListView(LoginRequiredMixin, ListView):
    model = Stock
    template_name = 'inventory/stock_list.html'
    context_object_name = 'stocks'
    paginate_by = 20

    def get_queryset(self):
        queryset = Stock.objects.select_related('product', 'location')

        search = self.request.GET.get('search')
        location = self.request.GET.get('location')

        try:
            if search:
                queryset = queryset.filter(
                    Q(product__sku__icontains=search) |
                    Q(product__name__icontains=search)
                )
            if location:
                queryset = queryset.filter(location_id=location)
        except Exception:
            logger.exception('Error building Stock queryset user=%s search=%s location=%s',
                             getattr(self.request.user, 'id', None), search, location)
            raise

        logger.info('StockListView get_queryset user=%s search=%s location=%s',
                    getattr(self.request.user, 'id', None), search, location)
        return queryset


class StockAdjustView(LoginRequiredMixin, CreateView):
    model = StockMovement
    template_name = 'inventory/stock_adjust_form.html'
    fields = ['product', 'movement_type', 'quantity', 'from_location',
              'to_location', 'reference', 'notes']
    success_url = reverse_lazy('inventory:stock_list')

    def get_success_url(self):
        # Evita el error de Django genérico al formatear self.success_url con self.object
        return reverse_lazy('inventory:stock_list')


    def form_valid(self, form):
        """Registra el movimiento y actualiza la tabla Stock.

        Actualmente, este módulo sólo guardaba StockMovement y NO actualizaba
        Stock.quantity, por eso en el módulo de Stock no se veía el ingreso.
        """
        movement_type = form.cleaned_data.get('movement_type')
        quantity = form.cleaned_data.get('quantity')
        product = form.cleaned_data.get('product')
        from_location = form.cleaned_data.get('from_location')
        to_location = form.cleaned_data.get('to_location')

        logger.info(
            'StockAdjustView form_valid start user=%s movement_type=%s product_id=%s quantity=%s from_location_id=%s to_location_id=%s',
            getattr(self.request.user, 'id', None),
            movement_type,
            getattr(product, 'id', None),
            quantity,
            getattr(from_location, 'id', None),
            getattr(to_location, 'id', None),
        )

        # Validaciones mínimas (evitar errores silenciosos)
        if movement_type == 'in' and not to_location:
            messages.error(self.request, 'Debe seleccionar ubicación destino para una entrada.')
            return self.form_invalid(form)

        if movement_type in ['out', 'adjustment'] and not from_location:
            messages.error(self.request, 'Debe seleccionar ubicación origen para una salida/ajuste.')
            return self.form_invalid(form)

        if movement_type == 'transfer' and (not from_location or not to_location):
            messages.error(self.request, 'Debe seleccionar origen y destino para una transferencia.')
            return self.form_invalid(form)

        # Validar stock disponible para salidas
        if movement_type in ['out', 'adjustment', 'transfer'] and from_location:
            stock = Stock.objects.filter(product=product, location=from_location).first()
            available = stock.available_quantity if stock else 0
            if not stock or available < quantity:
                messages.error(self.request, f'Stock insuficiente. Disponible: {available}, Solicitado: {quantity}')
                return self.form_invalid(form)

        try:
            with transaction.atomic():
                movement = form.save(commit=False)
                movement.user = self.request.user
                movement.save()

                if movement_type == 'in':
                    stock, _created = Stock.objects.get_or_create(
                        product=product,
                        location=to_location,
                        defaults={'quantity': 0, 'reserved_quantity': 0},
                    )
                    stock.quantity += quantity
                    stock.save()

                elif movement_type in ['out', 'adjustment']:
                    stock = Stock.objects.get(product=product, location=from_location)
                    stock.quantity -= quantity
                    stock.save()

                elif movement_type == 'transfer':
                    stock_from = Stock.objects.get(product=product, location=from_location)
                    stock_from.quantity -= quantity
                    stock_from.save()

                    stock_to, _created = Stock.objects.get_or_create(
                        product=product,
                        location=to_location,
                        defaults={'quantity': 0, 'reserved_quantity': 0},
                    )
                    stock_to.quantity += quantity
                    stock_to.save()

        except Exception:
            logger.exception('StockAdjustView form_valid error user=%s movement_type=%s product_id=%s quantity=%s',
                             getattr(self.request.user, 'id', None), movement_type, getattr(product, 'id', None), quantity)
            raise

        messages.success(self.request, 'Stock ajustado exitosamente.')
        return redirect(self.get_success_url())



# Movement Views
class MovementListView(LoginRequiredMixin, ListView):
    model = StockMovement
    template_name = 'inventory/movement_list.html'
    context_object_name = 'movements'
    paginate_by = 20

    def get_queryset(self):
        queryset = StockMovement.objects.select_related('product', 'from_location', 'to_location', 'user')

        movement_type = self.request.GET.get('movement_type')
        product = self.request.GET.get('product')

        try:
            if movement_type:
                queryset = queryset.filter(movement_type=movement_type)
            if product:
                queryset = queryset.filter(product_id=product)
        except Exception:
            logger.exception('Error building Movement queryset user=%s movement_type=%s product=%s',
                             getattr(self.request.user, 'id', None), movement_type, product)
            raise

        logger.info('MovementListView get_queryset user=%s movement_type=%s product=%s',
                    getattr(self.request.user, 'id', None), movement_type, product)
        return queryset


class MovementCreateView(LoginRequiredMixin, CreateView):
    model = StockMovement
    template_name = 'inventory/movement_form.html'
    fields = ['product', 'movement_type', 'quantity', 'from_location',
              'to_location', 'reference', 'notes']
    success_url = reverse_lazy('inventory:movement_list')

    def form_valid(self, form):
        """Valida que haya stock disponible antes de procesar el movimiento"""
        movement_type = form.cleaned_data.get('movement_type')
        quantity = form.cleaned_data.get('quantity')
        product = form.cleaned_data.get('product')
        from_location = form.cleaned_data.get('from_location')

        logger.info('MovementCreateView form_valid start user=%s movement_type=%s product_id=%s quantity=%s from_location_id=%s',
                    getattr(self.request.user, 'id', None), movement_type,
                    getattr(product, 'id', None), quantity, getattr(from_location, 'id', None))

        # Validar stock disponible para movimientos de salida
        if movement_type in ['out', 'transfer'] and from_location:
            stock = Stock.objects.filter(
                product=product,
                location=from_location
            ).first()

            if not stock or stock.available_quantity < quantity:
                available = stock.available_quantity if stock else 0
                logger.info('MovementCreateView stock_insufficient user=%s movement_type=%s product_id=%s from_location_id=%s available=%s requested=%s',
                            getattr(self.request.user, 'id', None), movement_type,
                            getattr(product, 'id', None), getattr(from_location, 'id', None), available, quantity)
                messages.error(
                    self.request,
                    f'Stock insuficiente. Disponible: {available}, Solicitado: {quantity}'
                )
                return self.form_invalid(form)

        try:
            # Usar transacción atómica para asegurar integridad
            with transaction.atomic():
                # Crear el movimiento
                movement = form.save(commit=False)
                movement.user = self.request.user
                movement.save()

                # Actualizar stock según tipo de movimiento
                if movement_type == 'in':
                    stock, created = Stock.objects.get_or_create(
                        product=product,
                        location=movement.to_location,
                        defaults={'quantity': 0}
                    )
                    before_qty = stock.quantity
                    stock.quantity += quantity
                    stock.save()
                    logger.info('MovementCreateView applied IN user=%s movement_id=%s product_id=%s to_location_id=%s before=%s after=%s quantity=%s',
                                getattr(self.request.user, 'id', None), movement.id,
                                getattr(product, 'id', None), getattr(movement.to_location, 'id', None),
                                before_qty, stock.quantity, quantity)

                elif movement_type in ['out', 'adjustment']:
                    stock = Stock.objects.get(product=product, location=from_location)
                    before_qty = stock.quantity
                    stock.quantity -= quantity
                    stock.save()
                    logger.info('MovementCreateView applied OUT/ADJUST user=%s movement_id=%s product_id=%s from_location_id=%s before=%s after=%s quantity=%s',
                                getattr(self.request.user, 'id', None), movement.id,
                                getattr(product, 'id', None), getattr(from_location, 'id', None),
                                before_qty, stock.quantity, quantity)

                elif movement_type == 'transfer':
                    stock_from = Stock.objects.get(product=product, location=from_location)
                    before_from = stock_from.quantity
                    stock_from.quantity -= quantity
                    stock_from.save()

                    stock_to, created = Stock.objects.get_or_create(
                        product=product,
                        location=movement.to_location,
                        defaults={'quantity': 0}
                    )
                    before_to = stock_to.quantity
                    stock_to.quantity += quantity
                    stock_to.save()

                    logger.info('MovementCreateView applied TRANSFER user=%s movement_id=%s product_id=%s from_location_id=%s before_from=%s after_from=%s to_location_id=%s before_to=%s after_to=%s quantity=%s',
                                getattr(self.request.user, 'id', None), movement.id,
                                getattr(product, 'id', None), getattr(from_location, 'id', None),
                                before_from, stock_from.quantity, getattr(movement.to_location, 'id', None),
                                before_to, stock_to.quantity, quantity)
        except Exception:
            logger.exception('MovementCreateView form_valid error user=%s movement_type=%s product_id=%s quantity=%s from_location_id=%s',
                             getattr(self.request.user, 'id', None), movement_type,
                             getattr(product, 'id', None), quantity, getattr(from_location, 'id', None))
            raise

        messages.success(self.request, 'Movimiento registrado exitosamente.')
        logger.info('MovementCreateView form_valid success user=%s movement_type=%s product_id=%s quantity=%s',
                    getattr(self.request.user, 'id', None), movement_type, getattr(product, 'id', None), quantity)
        return redirect(self.get_success_url())


# Report Views
class InventoryReportView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'inventory/inventory_report.html'
    context_object_name = 'products'
    paginate_by = 50

    def get_queryset(self):
        logger.info('InventoryReportView get_queryset user=%s', getattr(self.request.user, 'id', None))
        return Product.objects.select_related('category', 'brand').filter(is_active=True)


class LastProductsView(LoginRequiredMixin, ListView):
    model = Product
    template_name = 'inventory/last_products.html'
    context_object_name = 'products'

    def get_queryset(self):
        return Product.objects.select_related('category', 'brand').filter(is_active=True).order_by('-created_at')[:10]


class LowStockReportView(LoginRequiredMixin, ListView):

    model = Product
    template_name = 'inventory/low_stock_report.html'
    context_object_name = 'products'
    paginate_by = 50  # Agregado para mejor rendimiento

    def get_queryset(self):
        from django.db.models import Sum, IntegerField
        from django.db.models.functions import Coalesce

        logger.info('LowStockReportView get_queryset user=%s', getattr(self.request.user, 'id', None))
        products = Product.objects.filter(is_active=True).annotate(
            total_stock=Coalesce(Sum('stocks__quantity', output_field=IntegerField()), 0)
        ).filter(total_stock__lte=0)

        return products


