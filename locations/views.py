# -*- coding: utf-8 -*-
from django.shortcuts import render
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q
from .models import Country, State, City, Warehouse, Zone, Aisle, Rack, Bin


# Warehouse Views
class WarehouseListView(LoginRequiredMixin, ListView):
    model = Warehouse
    template_name = 'locations/warehouse_list.html'
    context_object_name = 'warehouses'
    paginate_by = 20

    def get_queryset(self):
        queryset = Warehouse.objects.select_related('city', 'city__state', 'city__state__country')
        
        search = self.request.GET.get('search')
        city = self.request.GET.get('city')
        
        if search:
            queryset = queryset.filter(
                Q(code__icontains=search) | 
                Q(name__icontains=search)
            )
        if city:
            queryset = queryset.filter(city_id=city)
            
        return queryset


class WarehouseDetailView(LoginRequiredMixin, DetailView):
    model = Warehouse
    template_name = 'locations/warehouse_detail.html'
    context_object_name = 'warehouse'


class WarehouseCreateView(LoginRequiredMixin, CreateView):
    model = Warehouse
    template_name = 'locations/warehouse_form.html'
    fields = ['code', 'name', 'description', 'address', 'city', 'is_active', 'is_default', 'capacity']
    success_url = reverse_lazy('locations:warehouse_list')

    def form_valid(self, form):
        messages.success(self.request, 'Almacén creado exitosamente.')
        return super().form_valid(form)


class WarehouseUpdateView(LoginRequiredMixin, UpdateView):
    model = Warehouse
    template_name = 'locations/warehouse_form.html'
    fields = ['code', 'name', 'description', 'address', 'city', 'is_active', 'is_default', 'capacity']
    
    def get_success_url(self):
        return reverse_lazy('locations:warehouse_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Almacén actualizado exitosamente.')
        return super().form_valid(form)


class WarehouseDeleteView(LoginRequiredMixin, DeleteView):
    model = Warehouse
    template_name = 'locations/warehouse_confirm_delete.html'
    success_url = reverse_lazy('locations:warehouse_list')

    def form_valid(self, form):
        messages.success(self.request, 'Almacén eliminado exitosamente.')
        return super().form_valid(form)


# Zone Views
class ZoneListView(LoginRequiredMixin, ListView):
    model = Zone
    template_name = 'locations/zone_list.html'
    context_object_name = 'zones'
    paginate_by = 20

    def get_queryset(self):
        queryset = Zone.objects.select_related('warehouse')
        
        warehouse = self.request.GET.get('warehouse')
        zone_type = self.request.GET.get('zone_type')
        
        if warehouse:
            queryset = queryset.filter(warehouse_id=warehouse)
        if zone_type:
            queryset = queryset.filter(zone_type=zone_type)
            
        return queryset


class ZoneCreateView(LoginRequiredMixin, CreateView):
    model = Zone
    template_name = 'locations/zone_form.html'
    fields = ['warehouse', 'name', 'zone_type', 'description', 'is_active']
    success_url = reverse_lazy('locations:zone_list')

    def form_valid(self, form):
        messages.success(self.request, 'Zona creada exitosamente.')
        return super().form_valid(form)


class ZoneUpdateView(LoginRequiredMixin, UpdateView):
    model = Zone
    template_name = 'locations/zone_form.html'
    fields = ['warehouse', 'name', 'zone_type', 'description', 'is_active']
    success_url = reverse_lazy('locations:zone_list')

    def form_valid(self, form):
        messages.success(self.request, 'Zona actualizada exitosamente.')
        return super().form_valid(form)


class ZoneDeleteView(LoginRequiredMixin, DeleteView):
    model = Zone
    template_name = 'locations/zone_confirm_delete.html'
    success_url = reverse_lazy('locations:zone_list')

    def form_valid(self, form):
        messages.success(self.request, 'Zona eliminada exitosamente.')
        return super().form_valid(form)


# Location (Bin) Views
class LocationListView(LoginRequiredMixin, ListView):
    model = Bin
    template_name = 'locations/location_list.html'
    context_object_name = 'locations'
    paginate_by = 20

    def get_queryset(self):
        queryset = Bin.objects.select_related('rack__aisle__zone__warehouse')
        
        warehouse = self.request.GET.get('warehouse')
        
        if warehouse:
            queryset = queryset.filter(rack__aisle__zone__warehouse_id=warehouse)
            
        return queryset


class LocationCreateView(LoginRequiredMixin, CreateView):
    model = Bin
    template_name = 'locations/location_form.html'
    fields = ['rack', 'level', 'position', 'max_weight', 'max_volume', 'is_active', 'is_picking_location']
    success_url = reverse_lazy('locations:location_list')

    def form_valid(self, form):
        messages.success(self.request, 'Ubicación creada exitosamente.')
        return super().form_valid(form)


class LocationUpdateView(LoginRequiredMixin, UpdateView):
    model = Bin
    template_name = 'locations/location_form.html'
    fields = ['rack', 'level', 'position', 'max_weight', 'max_volume', 'is_active', 'is_picking_location']
    success_url = reverse_lazy('locations:location_list')

    def form_valid(self, form):
        messages.success(self.request, 'Ubicación actualizada exitosamente.')
        return super().form_valid(form)


class LocationDeleteView(LoginRequiredMixin, DeleteView):
    model = Bin
    template_name = 'locations/location_confirm_delete.html'
    success_url = reverse_lazy('locations:location_list')

    def form_valid(self, form):
        messages.success(self.request, 'Ubicación eliminada exitosamente.')
        return super().form_valid(form)


# Geographic Views
class CountryListView(LoginRequiredMixin, ListView):
    model = Country
    template_name = 'locations/country_list.html'
    context_object_name = 'countries'


class CountryCreateView(LoginRequiredMixin, CreateView):
    model = Country
    template_name = 'locations/country_form.html'
    fields = ['name', 'code', 'is_active']
    success_url = reverse_lazy('locations:country_list')

    def form_valid(self, form):
        messages.success(self.request, 'País creado exitosamente.')
        return super().form_valid(form)


class StateListView(LoginRequiredMixin, ListView):
    model = State
    template_name = 'locations/state_list.html'
    context_object_name = 'states'

    def get_queryset(self):
        queryset = State.objects.select_related('country')
        country = self.request.GET.get('country')
        if country:
            queryset = queryset.filter(country_id=country)
        return queryset


class StateCreateView(LoginRequiredMixin, CreateView):
    model = State
    template_name = 'locations/state_form.html'
    fields = ['name', 'country', 'code', 'is_active']
    success_url = reverse_lazy('locations:state_list')

    def form_valid(self, form):
        messages.success(self.request, 'Estado/Provincia creado exitosamente.')
        return super().form_valid(form)


class CityListView(LoginRequiredMixin, ListView):
    model = City
    template_name = 'locations/city_list.html'
    context_object_name = 'cities'

    def get_queryset(self):
        queryset = City.objects.select_related('state__country')
        state = self.request.GET.get('state')
        if state:
            queryset = queryset.filter(state_id=state)
        return queryset


class CityCreateView(LoginRequiredMixin, CreateView):
    model = City
    template_name = 'locations/city_form.html'
    fields = ['name', 'state', 'is_active']
    success_url = reverse_lazy('locations:city_list')

    def form_valid(self, form):
        messages.success(self.request, 'Ciudad creada exitosamente.')
        return super().form_valid(form)

