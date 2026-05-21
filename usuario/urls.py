from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    
    path('', auth_views.LoginView.as_view(template_name='usuario/login.html'), name='login_raiz'),
    # --- INICIO DE SESIÓN ---
    path('login/', auth_views.LoginView.as_view(template_name='usuario/login.html'), name='login'),
    
    # --- CERRAR SESIÓN ---
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # --- REGISTRO ---
    path('registro/', views.registro_view, name='registro'),

    # --- OLVIDÉ MI CONTRASEÑA (Flujo de 4 pasos) ---
    # 1. El usuario pide resetear
    path('password-reset/', 
         auth_views.PasswordResetView.as_view(template_name='usuario/password_reset.html'), 
         name='password_reset'),
    
    # 2. Mensaje de "Correo enviado"
    path('password-reset/done/', 
         auth_views.PasswordResetDoneView.as_view(template_name='usuario/password_reset_done.html'), 
         name='password_reset_done'),

     path('password-reset-confirm/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(template_name='usuario/password_reset_confirm.html'),
         name='password_reset_confirm'),

    path('password-reset-complete/',
         auth_views.PasswordResetCompleteView.as_view(template_name='usuario/password_reset_complete.html'),
         name='password_reset_complete'),
     
     path('perfil/', views.perfil_view, name='perfil'),  # ya está bien


]