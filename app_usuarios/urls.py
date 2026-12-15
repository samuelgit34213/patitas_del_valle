"""Codigo de usuarios, perfiles y mascotas."""

from django.contrib.auth import views as vistas_auth
from django.urls import path

from . import views

urlpatterns = [
    path('registro/', views.registro, name='registro'),
    path('login/', views.iniciar_sesion, name='login'),
    path('confirmar/<uidb64>/<token>/', views.confirmar_correo, name='confirmar_correo'),
    path('logout/', views.cerrar_sesion, name='logout'),
    path('perfil/', views.perfil, name='perfil'),
    path('mascotas/', views.mis_mascotas, name='mis_mascotas'),
    path('mascotas/nueva/', views.nueva_mascota, name='nueva_mascota'),
    # Recuperación de contraseña
    path('recuperar/', views.RecuperarPasswordView.as_view(), name='recuperar_password'),
    path(
        'recuperar/enviado/',
        vistas_auth.PasswordResetDoneView.as_view(template_name='app_usuarios/recuperar_password_enviado.html'),
        name='recuperar_password_enviado',
    ),
    path('restablecer/<uidb64>/<token>/', views.RestablecerPasswordView.as_view(), name='restablecer_password'),
    path(
        'restablecer/completo/',
        vistas_auth.PasswordResetCompleteView.as_view(template_name='app_usuarios/restablecer_password_completo.html'),
        name='restablecer_password_completo',
    ),
]
