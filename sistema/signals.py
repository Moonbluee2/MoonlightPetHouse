from django.db.models.signals import post_save, post_migrate
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.db.utils import OperationalError, ProgrammingError
from .models import Perfil
#from sistema.models import Turno

@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    if created:
        Perfil.objects.create(usuario=instance)

@receiver(post_save, sender=User)
def guardar_perfil_usuario(sender, instance, **kwargs):
    if hasattr(instance, 'perfil'):
        instance.perfil.save()

# @receiver(post_migrate)
# def create_turnos(sender, **kwargs):
#     try:
#        Turno.objects.get_or_create(tipo='dia', defaults={'encargado': 'Encargado Día'})
#         Turno.objects.get_or_create(tipo='noche', defaults={'encargado': 'Encargado Noche'})
#     except (OperationalError, ProgrammingError):
#         # La tabla aún no existe — ignoramos el error en esta etapa
#         pass