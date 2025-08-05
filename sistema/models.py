from django.db import models
from django.contrib.auth.models import User
from django.utils.crypto import get_random_string
from django.utils.timezone import now

class Grupo(models.Model):
    nombre = models.CharField(max_length=50)  # Ej: Guardería, Veterinaria, Estética

    def __str__(self):
        return self.nombre

class Perfil(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.usuario.first_name} {self.usuario.last_name}"

class CategoriaGasto(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre

class Turno(models.Model):
    NOMBRE_CHOICES = [
        ('Diurno', 'Diurno'),
        ('Nocturno', 'Nocturno'),
    ]

    nombre = models.CharField(max_length=20, choices=NOMBRE_CHOICES, unique=True)
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    def __str__(self):
        return f"{self.nombre} ({self.hora_inicio.strftime('%H:%M')} - {self.hora_fin.strftime('%H:%M')})"
    
class Gasto(models.Model):
    categoria = models.ForeignKey(CategoriaGasto, on_delete=models.CASCADE)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateField(auto_now_add=True)
    descripcion = models.TextField(blank=True)

class CajaChica(models.Model):
    presupuesto_mensual = models.DecimalField(max_digits=10, decimal_places=2)
    gastos_total = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

class PresupuestoCategoria(models.Model):
    categoria = models.ForeignKey(CategoriaGasto, on_delete=models.CASCADE)
    monto_maximo = models.DecimalField(max_digits=10, decimal_places=2)

class Mascota(models.Model):
    ESPECIE_CHOICES = [
        ('Perro', 'Perro'),
        ('Gato', 'Gato'),
    ]

    SEXO_CHOICES = [
        ('M', 'Macho'),
        ('F', 'Hembra'),
    ]

    nombre = models.CharField(max_length=100)
    especie = models.CharField(max_length=10, choices=ESPECIE_CHOICES)
    raza = models.CharField(max_length=100)
    fecha_nacimiento = models.DateField()
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES)
    grupo = models.ForeignKey(Grupo, on_delete=models.SET_NULL, null=True)

    tiene_alergia = models.BooleanField(default=False)
    cual_alergia = models.CharField(max_length=255, blank=True, null=True)
    enfermedad = models.TextField(blank=True)

    perfil = models.ForeignKey(Perfil, on_delete=models.SET_NULL, null=True, blank=True, related_name='mascotas')

    firma_reglamento = models.BooleanField()
    fecha_ingreso = models.DateField()
    observaciones = models.TextField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.nombre} ({self.especie})"


class Estancia(models.Model):
    TURNO_CHOICES = [
        ('dia', 'Día'),
        ('noche', 'Noche'),
    ]
    mascota = models.CharField(max_length=100)
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    turno = models.CharField(max_length=10, choices=TURNO_CHOICES)

    def __str__(self):
        return f"{self.mascota.nombre} ({self.turno})"
    
class Pago(models.Model):
    folio = models.CharField(max_length=100)  # ¡Asegúrate que esté aquí!
    cantidad = models.DecimalField(max_digits=8, decimal_places=2)
    metodo_pago = models.CharField(max_length=100)
    tipo_pago = models.CharField(max_length=100)
    fecha_pago = models.DateTimeField(default=now)
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE)

    def save(self, *args, **kwargs):
        if not self.folio:
            self.folio = get_random_string(length=10).upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Pago de {self.mascota.nombre} - {self.cantidad} MXN"

class Empresa(models.Model):
    nombre = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='logos/')
    direccion = models.TextField()
    rfc = models.CharField(max_length=13)
    telefono = models.CharField(max_length=15)
    email = models.EmailField()
    web = models.URLField()

    def __str__(self):
        return self.nombre
