from django import forms
from .models import Mascota, Pago, Perfil, Estancia
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm


class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Correo electrónico")

    class Meta:
        model = User
        fields = ["first_name", "last_name", "username", "email", "password1", "password2"]

class CustomLoginForm(AuthenticationForm):
    username = forms.CharField(label="Usuario", max_length=150, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Nombre de usuario'
    }))
    password = forms.CharField(label="Contraseña", widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Contraseña'
    }))
    
class PerfilForm(forms.ModelForm):
    class Meta:
        model = Perfil
        fields = ['telefono']
        widgets = {
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingresa tu teléfono'}),
        }

class MascotaForm(forms.ModelForm):
    class Meta:
        model = Mascota
        fields = '__all__'
        widgets = {
            'fecha_nacimiento': forms.DateInput(attrs={'type': 'date'}),
            'fecha_ingreso': forms.DateInput(attrs={'type': 'date'}),
            'observaciones': forms.Textarea(attrs={'rows': 3}),
        }

class PagoForm(forms.ModelForm):
    class Meta:
        model = Pago
        fields = ['mascota', 'cantidad', 'fecha_pago', 'tipo_pago', 'metodo_pago']
        widgets = {
            'fecha_pago': forms.DateInput(attrs={'type': 'date'}),
        }

class EstanciaForm(forms.ModelForm):
    class Meta:
        model = Estancia
        fields = ['mascota', 'fecha_inicio', 'fecha_fin', 'turno']
        widgets = {
            'fecha_inicio': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'fecha_fin': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'mascota': forms.TextInput(attrs={'placeholder': 'Nombre de la mascota'}),
        }
