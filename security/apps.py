# -*- coding: utf-8 -*-
from django.apps import AppConfig


class SecurityConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'security'
    verbose_name = 'Seguridad y Auditoría'

    def ready(self):
        # Importar signals cuando la app esté lista
        import security.signals

