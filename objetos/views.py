from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import ReportarObjetoForm
from django.db.models import Q
from .models import Objeto, Ubicacion
from .utils import generar_embedding, buscar_por_similitud, buscar_por_similitud_vec
import json


@login_required
def reportar_view(request):
    if request.method == 'POST':

        #  Si viene confirmación del usuario
        if request.POST.get('confirmado') == 'si':
            form = ReportarObjetoForm(request.POST, request.FILES)
            if form.is_valid():
                objeto = form.save(commit=False)
                objeto.usuario_reporta = request.user
                objeto.estado = 'PERDIDO' if objeto.tipo_entrega == 'NADA' else 'ENCONTRADO'
                try:
                    texto  = f"{objeto.nombre} {objeto.descripcion} {objeto.categoria}"
                    vector = generar_embedding(texto)
                    objeto.embedding = json.dumps(vector)
                except Exception as e:
                    print(f"Error embedding: {e}")
                objeto.save()
                messages.success(request, '¡Objeto reportado exitosamente!')
                return redirect('buscar')

        # Flujo normal 
        form = ReportarObjetoForm(request.POST, request.FILES)
        if form.is_valid():
            nombre      = form.cleaned_data['nombre']
            descripcion = form.cleaned_data['descripcion']
            categoria   = form.cleaned_data['categoria']

            # Buscar similares con IA
            similares_ia = []
            try:
                texto        = f"{nombre} {descripcion} {categoria}"
                query_vec    = generar_embedding(texto)
                todos        = Objeto.objects.exclude(estado='RECLAMADO')
                similares_ia = buscar_por_similitud_vec(query_vec, todos, umbral=0.65)
            except Exception as e:
                print(f"Error IA duplicados: {e}")

            if similares_ia:
                # Hay posibles duplicados → página de confirmación
                return render(request, 'objeto/confirmar_reporte.html', {
                    'form':        form,
                    'similares':   similares_ia,
                    'post_data':   request.POST,
                })

            # Sin duplicados → guardar directo
            objeto = form.save(commit=False)
            objeto.usuario_reporta = request.user
            objeto.estado = 'PERDIDO' if objeto.tipo_entrega == 'NADA' else 'ENCONTRADO'
            try:
                texto  = f"{objeto.nombre} {objeto.descripcion} {objeto.categoria}"
                vector = generar_embedding(texto)
                objeto.embedding = json.dumps(vector)
            except Exception as e:
                print(f"Error embedding: {e}")
            objeto.save()
            messages.success(request, '¡Objeto reportado exitosamente!')
            return redirect('buscar')

    else:
        form = ReportarObjetoForm()

    return render(request, 'objeto/reportar.html', {'form': form})

def buscar_view(request):

    #  Filtros 
    query      = request.GET.get('q', '').strip()
    categoria  = request.GET.get('categoria', '')
    ubicacion  = request.GET.get('ubicacion', '')
    estado     = request.GET.get('estado', '')

    objetos = Objeto.objects.all().order_by('-fecha_registro')

    if categoria:
        objetos = objetos.filter(categoria=categoria)
    if ubicacion:
        objetos = objetos.filter(ubicacion_oficial_id=ubicacion)
    if estado:
        objetos = objetos.filter(estado=estado)

    ia_usada = False

    if query:
        try:
            resultados_ia = buscar_por_similitud(query, objetos)
            if resultados_ia:
                # IA encontró algo
                objetos  = resultados_ia
                ia_usada = True
            else:
                # IA funcionó pero no encontró nada — usa Django
                objetos = objetos.filter(
                    Q(nombre__icontains=query) | Q(descripcion__icontains=query)
                )
        except Exception as e:
            print(f"Error en búsqueda IA: {e}")
            # Fallback al buscador simple
            objetos = objetos.filter(
                Q(nombre__icontains=query) | Q(descripcion__icontains=query)
            )

    context = {
        'objetos':     objetos,
        'ubicaciones': Ubicacion.objects.all(),
        'categorias':  Objeto.CATEGORIAS,
        'estados': [
        ('PERDIDO',    'Perdido'),
        ('ENCONTRADO', 'Encontrado'),
        ('RECLAMADO',  'Reclamado'),
        ],
        # Para mantener los filtros activos en el form
        'q':           query,
        'sel_categoria': categoria,
        'sel_ubicacion': ubicacion,
        'sel_estado':    estado,
        'ia_usada':      ia_usada,

    }
    return render(request, 'objeto/buscar.html', context)

@login_required
def detalle_view(request, pk):
    objeto = get_object_or_404(Objeto, pk=pk)
    similares = Objeto.objects.filter(
        categoria=objeto.categoria
    ).exclude(pk=pk).exclude(estado='RECLAMADO')[:4]

    return render(request, 'objeto/detalle.html', {
        'objeto':   objeto,
        'similares': similares,
    })


@login_required
def reclamar_view(request, pk):
    objeto = get_object_or_404(Objeto, pk=pk)

    if request.method == 'POST':
        objeto.estado        = 'RECLAMADO'
        objeto.reclamado_por = request.user
        objeto.save()
        messages.success(request, '¡Objeto reclamado! Pronto te contactarán.')
        return redirect('buscar')

    return redirect('detalle', pk=pk)

@login_required
def editar_objeto(request, pk):
    objeto = get_object_or_404(Objeto, pk=pk, usuario_reporta=request.user)

    # Solo si nadie lo ha reclamado
    if objeto.estado == 'RECLAMADO':
        messages.error(request, 'No puedes editar un objeto ya reclamado.')
        return redirect('perfil')

    if request.method == 'POST':
        form = ReportarObjetoForm(request.POST, request.FILES, instance=objeto)
        if form.is_valid():
            objeto = form.save(commit=False)
            # Regenerar embedding con los nuevos datos
            try:
                texto  = f"{objeto.nombre} {objeto.descripcion} {objeto.categoria}"
                vector = generar_embedding(texto)
                objeto.embedding = json.dumps(vector)
            except Exception as e:
                print(f"Error regenerando embedding: {e}")
            objeto.save()
            messages.success(request, '¡Reporte actualizado exitosamente!')
            return redirect('perfil')
    else:
        form = ReportarObjetoForm(instance=objeto)

    return render(request, 'objeto/editar_objeto.html', {
        'form':   form,
        'objeto': objeto,
    })


@login_required
def eliminar_objeto(request, pk):
    objeto = get_object_or_404(Objeto, pk=pk, usuario_reporta=request.user)

    if objeto.estado == 'RECLAMADO':
        messages.error(request, 'No puedes eliminar un objeto ya reclamado.')
        return redirect('perfil')

    if request.method == 'POST':
        objeto.delete()
        messages.success(request, 'Reporte eliminado correctamente.')
        return redirect('perfil')

    return render(request, 'objeto/confirmar_eliminar.html', {'objeto': objeto})