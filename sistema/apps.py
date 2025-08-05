from django.apps import AppConfig
from django.db import OperationalError

class SistemaConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'sistema'

    def ready(self):
        import sistema.signals  # importa las señales aquí
        #from .models import Turno
        #try:
         #   Turno.objects.get_or_create(tipo='dia', defaults={'encargado': 'Encargado Día'})
          #  Turno.objects.get_or_create(tipo='noche', defaults={'encargado': 'Encargado Noche'})
        #except OperationalError:
            # La base de datos aún no está lista (por ejemplo, durante migraciones)
         #   pass