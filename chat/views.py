from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils.decorators import method_decorator
import json
from .models import Conversacion, Mensaje
from objetos.models import Objeto

# Create your views here.


@login_required
def iniciar_o_abrir_chat(request, objeto_pk):
    objeto = get_object_or_404(Objeto, pk=objeto_pk)

    # ── Si ya existe una conversación para este objeto
    # y el usuario es participante → abrirla directamente
    from .models import Conversacion
    conversacion_existente = Conversacion.objects.filter(
        objeto=objeto
    ).filter(
        emisor=request.user
    ) | Conversacion.objects.filter(
        objeto=objeto
    ).filter(
        receptor=request.user
    )

    if conversacion_existente.exists():
        conversacion = conversacion_existente.first()
        conversacion.mensajes.exclude(autor=request.user).update(leido=True)
        mensajes = conversacion.mensajes.all()
        return render(request, 'chat/chat.html', {
            'conversacion': conversacion,
            'mensajes':     mensajes,
            'objeto':       objeto,
        })

    # ── Si no existe → validar que puede crear una
    if not objeto.chat_habilitado:
        messages.error(request, 'Este objeto no tiene chat disponible.')
        return redirect('detalle', pk=objeto_pk)

    if request.user == objeto.usuario_reporta:
        messages.error(request, 'No puedes contactarte contigo mismo.')
        return redirect('detalle', pk=objeto_pk)

    # ── Crear nueva conversación
    conversacion = Conversacion.objects.create(
        objeto=objeto,
        receptor=objeto.usuario_reporta,
        emisor=request.user,
    )

    return render(request, 'chat/chat.html', {
        'conversacion': conversacion,
        'mensajes':     [],
        'objeto':       objeto,
    })

@login_required
@require_POST
def enviar_mensaje(request, conversacion_pk):
    conversacion = get_object_or_404(Conversacion, pk=conversacion_pk)

    # Solo los participantes pueden escribir
    if request.user not in [conversacion.emisor, conversacion.receptor]:
        return JsonResponse({'error': 'No autorizado'}, status=403)

    data = json.loads(request.body)
    contenido = data.get('contenido', '').strip()

    if not contenido:
        return JsonResponse({'error': 'Mensaje vacío'}, status=400)

    mensaje = Mensaje.objects.create(
        conversacion=conversacion,
        autor=request.user,
        contenido=contenido,
    )

    return JsonResponse({
        'id':          mensaje.pk,
        'contenido':   mensaje.contenido,
        'autor':       mensaje.autor.first_name or mensaje.autor.username,
        'es_propio':   True,
        'fecha_envio': mensaje.fecha_envio.strftime('%H:%M'),
    })


@login_required
def mis_chats(request):
    conversaciones = Conversacion.objects.filter(
        emisor=request.user
    ) | Conversacion.objects.filter(
        receptor=request.user
    )
    conversaciones = conversaciones.order_by('-fecha_creacion')

    # Agregar conteo de no leídos por conversación
    for conv in conversaciones:
        conv.no_leidos = conv.mensajes.filter(
            leido=False
        ).exclude(autor=request.user).count()

    return render(request, 'chat/mis_chats.html', {
        'conversaciones': conversaciones,
    })


@login_required
def mensajes_nuevos(request, conversacion_pk):
    """Endpoint AJAX para polling de nuevos mensajes."""
    conversacion = get_object_or_404(Conversacion, pk=conversacion_pk)
    ultimo_id = int(request.GET.get('ultimo_id', 0))

    mensajes = conversacion.mensajes.filter(pk__gt=ultimo_id)
    mensajes.exclude(autor=request.user).update(leido=True)

    data = [{
        'id':        m.pk,
        'contenido': m.contenido,
        'autor':     m.autor.first_name or m.autor.username,
        'es_propio': m.autor == request.user,
        'fecha_envio': m.fecha_envio.strftime('%H:%M'),
    } for m in mensajes]

    return JsonResponse({'mensajes': data})