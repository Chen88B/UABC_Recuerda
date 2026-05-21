from django.db import models
from django.conf import settings
import json

# 1. Definimos Ubicacion PRIMERO
class Ubicacion(models.Model):
    nombre = models.CharField(max_length=100) # Ej: Facultad de Ingeniería
    edificio = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.nombre
# Create your models here.


class Objeto(models.Model):
    ESTADOS = [
        ('PERDIDO', 'Perdido'),
        ('ENCONTRADO', 'Encontrado'),
        ('ENTREGADO', 'Entregado'),
        ('RECLAMADO', 'Reclamado')
    ]
    
    TIPO_ENTREGA = [
        ('NADA', 'No lo tengo'),
        ('PERSONAL', 'Resguardo Personal '),
        ('OFICINA', 'Lo dejé en oficina/dirección '),
    ]

    CATEGORIAS = [
    ('ELECTRONICA', 'Electrónica'),
    ('ROPA', 'Ropa'),
    ('DOCUMENTOS', 'Documentos'),
    ('ACCESORIO', 'Accesorio'),
    ('OTRO', 'Otro'),
    ]

    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(help_text="Describe el objeto para que la IA lo encuentre")
    categoria = models.CharField(max_length=50, choices=CATEGORIAS) # Electrónica, Ropa, etc.
    foto = models.ImageField(upload_to='objetos/', blank=True, null=True)

    embedding = models.TextField(blank=True, null=True)

    def get_embedding_vector(self):
        if self.embedding:
            return json.loads(self.embedding)
        return None
    
    # RELACIONES
    usuario_reporta = models.ForeignKey('usuario.Usuario', on_delete=models.CASCADE)
    ubicacion_oficial = models.ForeignKey(Ubicacion, on_delete=models.PROTECT)
    reclamado_por = models.ForeignKey(
        'usuario.Usuario',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='objetos_reclamados'
    )
    
    # LÓGICA DE ENTREGA Y CHAT
    lugar_especifico = models.CharField(max_length=200, help_text="Ej: En la jardinera frente al salón 102")
    estado = models.CharField(max_length=20, choices=ESTADOS, default='PERDIDO')
    tipo_entrega = models.CharField(max_length=20, choices=TIPO_ENTREGA)
    
    fecha_registro = models.DateTimeField(auto_now_add=True)

    @property
    def chat_habilitado(self):
        # El chat solo funciona si el usuario lo tiene consigo
        return self.tipo_entrega == 'PERSONAL' and self.estado == 'ENCONTRADO'
