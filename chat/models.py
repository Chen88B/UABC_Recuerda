from django.db import models
from django.conf import settings
# Create your models here.

class Conversacion(models.Model):
    objeto = models.OneToOneField(
        'objetos.Objeto',
        on_delete=models.CASCADE,
        related_name='conversacion'
    )
    # Quien encontró el objeto
    receptor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversaciones_receptor'
    )
    # Quien busca / reclama
    emisor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='conversaciones_emisor'
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    activa = models.BooleanField(default=True)

    def __str__(self):
        return f"Chat: {self.objeto.nombre} ({self.emisor} → {self.receptor})"


class Mensaje(models.Model):
    conversacion = models.ForeignKey(
        Conversacion,
        on_delete=models.CASCADE,
        related_name='mensajes'
    )
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='mensajes_enviados'
    )
    contenido = models.TextField()
    fecha_envio = models.DateTimeField(auto_now_add=True)
    leido = models.BooleanField(default=False)

    class Meta:
        ordering = ['fecha_envio']

    def __str__(self):
        return f"{self.autor.first_name}: {self.contenido[:40]}"