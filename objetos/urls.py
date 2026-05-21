from django.urls import path
from . import views

urlpatterns = [
    path('reportar/', views.reportar_view, name='reportar'),
    path('buscar/', views.buscar_view, name='buscar'),
    path('objeto/<int:pk>/',   views.detalle_view,  name='detalle'),
    path('objeto/<int:pk>/reclamar/', views.reclamar_view, name='reclamar'),
    path('objeto/<int:pk>/editar/',   views.editar_objeto, name='editar_objeto'),   
    path('objeto/<int:pk>/eliminar/',  views.eliminar_objeto, name='eliminar_objeto'),
]