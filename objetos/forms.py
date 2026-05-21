from django import forms
from .models import Objeto

class ReportarObjetoForm(forms.ModelForm):
    class Meta:
        model = Objeto
        fields = [
            'foto',
            'nombre',
            'categoria',
            'descripcion',
            'ubicacion_oficial',
            'lugar_especifico',
            'tipo_entrega',
        ]
        widgets = {
            'descripcion': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Color, marca, golpes, detalles únicos...'
            }),
            'lugar_especifico': forms.TextInput(attrs={
                'placeholder': 'Ej: Salón 6K, bancas frente al edificio 1D...'
            }),
        }
        labels = {
            'foto': 'Foto del objeto',
            'ubicacion_oficial': 'Facultad / Zona',
            'tipo_entrega': '¿Dónde está el objeto ahora?',
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['ubicacion_oficial'].empty_label = "Selecciona tu facultad"
        self.fields['foto'].required = False  # ← foto opcional
