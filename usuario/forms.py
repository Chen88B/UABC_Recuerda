from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from .models import Usuario

class RegistroCimarronForm(UserCreationForm):
    class Meta:
        model = Usuario
        # Estos son los campos que el backend va a "esperar" del frontend
        fields = ['username', 'first_name', 'email', 'matricula']

    # Lógica de validación específica para el email
    def clean_email(self):
        email = self.cleaned_data.get('email')
        
        # Verificamos que el correo termine exactamente en @uabc.edu.mx
        if not email.endswith('@uabc.edu.mx'):
            raise ValidationError(
                "Acceso denegado: Debes usar tu correo institucional de la UABC."
            )
        
        return email