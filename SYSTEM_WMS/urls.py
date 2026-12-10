"""
URL configuration for SYSTEM_WMS project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView
from django.contrib.auth.views import LoginView
from .views import LogoutView

urlpatterns = [
    path('', RedirectView.as_view(url='/reports/dashboard/', permanent=False), name='home'),
    path('admin/', admin.site.urls),
    
    # Custom logout view (accepts GET)
    path('accounts/logout/', LogoutView.as_view(), name='logout'),
    
    # Login URL using Django's built-in LoginView
    path('accounts/login/', LoginView.as_view(template_name='registration/login.html'), name='login'),
    
    # App URLs
    path('inventory/', include('inventory.urls', namespace='inventory')),
    path('locations/', include('locations.urls', namespace='locations')),
    path('reception/', include('reception.urls', namespace='reception')),
    path('orders/', include('orders.urls', namespace='orders')),
    path('reports/', include('reports.urls', namespace='reports')),
    path('security/', include('security.urls', namespace='security')),
    path('api/', include('api.urls', namespace='api')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

