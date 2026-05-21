from django.shortcuts import render, redirect
from .forms import RegistroCimarronForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from objetos.models import Objeto
# Create your views here.

def registro_view(request):
    if request.method == 'POST':
        form = RegistroCimarronForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "¡Cuenta creada con éxito! Ya puedes iniciar sesión.")
            return redirect('login') # Al terminar, lo mandamos a loguearse
        else:
            # Si el formulario tiene errores (ej: email no es UABC),
            # los mandamos como mensajes de error.
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error)
    else:
        form = RegistroCimarronForm()
    
    return render(request, 'usuario/registro.html', {'form': form})

# 2. VISTA DE LOGIN (Lógica de Django)
# No necesitas escribir una función, usaremos "auth_views.LoginView" directamente en el archivo URLS.

# 3. VISTA DE OLVIDO DE CONTRASEÑA
# También usaremos las que vienen con Django por seguridad.


@login_required
def perfil_view(request):
    mis_reportes = Objeto.objects.filter(
        usuario_reporta=request.user
    ).order_by('-fecha_registro')

    recuperados = mis_reportes.filter(estado='RECUPERADO').count()

    context = {
        'mis_reportes': mis_reportes,
        'total_reportes': mis_reportes.count(),
        'recuperados': recuperados,
    }
    return render(request, 'usuario/perfil.html', context)