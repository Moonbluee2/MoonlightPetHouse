from django.contrib import admin
from .models import Grupo, Mascota, Pago, Empresa, Perfil, CajaChica

admin.site.register(Grupo)
admin.site.register(Mascota)
admin.site.register(Pago)
admin.site.register(Empresa)
admin.site.register(CajaChica)

@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'telefono')
    search_fields = ('usuario__username', 'usuario__first_name', 'usuario__last_name', 'telefono')
