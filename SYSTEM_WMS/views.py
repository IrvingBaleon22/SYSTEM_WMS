# -*- coding: utf-8 -*-
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin


class LogoutView(TemplateView):
    """Vista de logout que acepta GET requests"""
    
    def get(self, request, *args, **kwargs):
        logout(request)
        return redirect('login')

