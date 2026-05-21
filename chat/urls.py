from django.urls import path
from . import views

urlpatterns = [
    path('chats/', views.mis_chats, name='mis_chats'),
    path('chat/<int:objeto_pk>/', views.iniciar_o_abrir_chat, name='iniciar_chat'),
    path('chat/enviar/<int:conversacion_pk>/', views.enviar_mensaje,  name='enviar_mensaje'),
    path('chat/polling/<int:conversacion_pk>/', views.mensajes_nuevos, name='mensajes_nuevos'),
]