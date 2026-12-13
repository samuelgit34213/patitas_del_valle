import re
from unittest import mock

from django.contrib.auth.models import Group, User
from django.core import mail
from django.test import TestCase
from django.urls import reverse

from .models import Perfil
from .permisos import ROL_ADMINISTRADOR, ROL_CLIENTE, crear_roles, es_administrador

DATOS_VALIDOS = {
    "first_name": "Laura",
    "last_name": "Gómez",
    "username": "laura",
    "email": "laura@correo.example",
    "email2": "laura@correo.example",
    "telefono": "3001234567",
    "barrio": "San Fernando",
    "direccion": "Calle 5 # 38-20",
    "password": "ClaveSegura#2026",
    "password2": "ClaveSegura#2026",
}


def enlace_del_correo():
    """Devuelve la ruta (sin dominio) del enlace de confirmación del último correo enviado."""
    return re.search(r"http://testserver(/usuarios/confirmar/\S+/)", mail.outbox[-1].body).group(1)


class RegistroTests(TestCase):
    def test_registro_valido_crea_cuenta_inactiva_y_envia_correo(self):
        respuesta = self.client.post(reverse("registro"), DATOS_VALIDOS)

        self.assertRedirects(respuesta, reverse("login"))
        usuario = User.objects.get(username="laura")
        self.assertFalse(usuario.is_active)
        self.assertTrue(Perfil.objects.filter(usuario=usuario, barrio="San Fernando").exists())
        self.assertTrue(usuario.groups.filter(name=ROL_CLIENTE).exists())
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["laura@correo.example"])
        self.assertIn("/usuarios/confirmar/", mail.outbox[0].body)
        # Todavía no tiene sesión: el perfil la manda al login
        self.assertEqual(self.client.get(reverse("perfil")).status_code, 302)

    def test_confirmar_el_correo_activa_la_cuenta_y_permite_ingresar(self):
        self.client.post(reverse("registro"), DATOS_VALIDOS)
        respuesta = self.client.get(enlace_del_correo())
        self.assertRedirects(respuesta, reverse("login"))
        self.assertTrue(User.objects.get(username="laura").is_active)

        respuesta = self.client.post(reverse("login"), {"username": "laura", "password": "ClaveSegura#2026"})
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_no_se_puede_ingresar_sin_confirmar_el_correo(self):
        self.client.post(reverse("registro"), DATOS_VALIDOS)
        respuesta = self.client.post(reverse("login"), {"username": "laura", "password": "ClaveSegura#2026"})
        self.assertContains(respuesta, "aún no está confirmada")
        self.assertContains(respuesta, "Reenviar correo de confirmación")
        self.assertEqual(self.client.get(reverse("perfil")).status_code, 302)

    def test_reenviar_el_correo_de_confirmacion(self):
        self.client.post(reverse("registro"), DATOS_VALIDOS)
        self.client.post(
            reverse("login"), {"username": "laura", "password": "ClaveSegura#2026", "reenviar": "1"}
        )
        self.assertEqual(len(mail.outbox), 2)

    def test_reenviar_con_clave_incorrecta_no_envia_nada(self):
        self.client.post(reverse("registro"), DATOS_VALIDOS)
        respuesta = self.client.post(reverse("login"), {"username": "laura", "password": "otra", "reenviar": "1"})
        self.assertContains(respuesta, "Usuario o contraseña incorrectos.")
        self.assertEqual(len(mail.outbox), 1)

    def test_enlace_alterado_no_activa_la_cuenta(self):
        self.client.post(reverse("registro"), DATOS_VALIDOS)
        enlace = enlace_del_correo()
        self.client.get(enlace[:-2] + "x/")
        self.assertFalse(User.objects.get(username="laura").is_active)

    def test_enlace_usado_dos_veces_no_falla(self):
        self.client.post(reverse("registro"), DATOS_VALIDOS)
        enlace = enlace_del_correo()
        self.client.get(enlace)
        respuesta = self.client.get(enlace, follow=True)
        self.assertEqual(respuesta.status_code, 200)
        self.assertTrue(User.objects.get(username="laura").is_active)

    def test_los_correos_deben_coincidir(self):
        datos = {**DATOS_VALIDOS, "email2": "otro@correo.example"}
        respuesta = self.client.post(reverse("registro"), datos)
        self.assertContains(respuesta, "Los correos electrónicos no coinciden.")
        self.assertFalse(User.objects.filter(username="laura").exists())
        self.assertEqual(len(mail.outbox), 0)

    def test_confirmacion_de_correo_ignora_mayusculas(self):
        datos = {**DATOS_VALIDOS, "email2": "LAURA@Correo.Example"}
        respuesta = self.client.post(reverse("registro"), datos)
        self.assertRedirects(respuesta, reverse("login"))

    def test_si_el_correo_no_se_puede_enviar_no_queda_el_usuario(self):
        with mock.patch("app_usuarios.views.enviar_confirmacion", side_effect=OSError("sin red")):
            respuesta = self.client.post(reverse("registro"), DATOS_VALIDOS)
        self.assertContains(respuesta, "No pudimos enviar el correo de confirmación")
        self.assertFalse(User.objects.filter(username="laura").exists())
        self.assertFalse(Perfil.objects.exists())

    def test_contrasenas_distintas_no_crean_usuario(self):
        datos = {**DATOS_VALIDOS, "password2": "otra-clave"}
        respuesta = self.client.post(reverse("registro"), datos)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Las contraseñas no coinciden.")
        self.assertFalse(User.objects.filter(username="laura").exists())

    def test_usuario_duplicado_es_rechazado(self):
        User.objects.create_user("laura", "otro@correo.example", "ClaveSegura#2026")
        respuesta = self.client.post(reverse("registro"), DATOS_VALIDOS)
        self.assertContains(respuesta, "Ese nombre de usuario ya está en uso.")
        self.assertEqual(User.objects.filter(username="laura").count(), 1)

    def test_correo_invalido_es_rechazado(self):
        respuesta = self.client.post(reverse("registro"), {**DATOS_VALIDOS, "email": "sin-arroba"})
        self.assertContains(respuesta, "El correo electrónico no es válido.")

    def test_telefono_debe_tener_10_digitos(self):
        respuesta = self.client.post(reverse("registro"), {**DATOS_VALIDOS, "telefono": "123"})
        self.assertContains(respuesta, "El teléfono debe tener 10 dígitos.")

    def test_contrasena_muy_comun_es_rechazada(self):
        datos = {**DATOS_VALIDOS, "password": "12345678", "password2": "12345678"}
        respuesta = self.client.post(reverse("registro"), datos)
        self.assertFalse(User.objects.filter(username="laura").exists())
        self.assertEqual(respuesta.status_code, 200)


class SesionTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user("carlos", "carlos@correo.example", "ClaveSegura#2026")

    def test_login_correcto(self):
        respuesta = self.client.post(reverse("login"), {"username": "carlos", "password": "ClaveSegura#2026"})
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_login_incorrecto_muestra_error(self):
        respuesta = self.client.post(reverse("login"), {"username": "carlos", "password": "mala"})
        self.assertContains(respuesta, "Usuario o contraseña incorrectos.")

    def test_pagina_protegida_redirige_al_login_con_next(self):
        respuesta = self.client.get(reverse("perfil"))
        self.assertRedirects(respuesta, f"{reverse('login')}?next={reverse('perfil')}")

    def test_login_vuelve_a_la_pagina_solicitada(self):
        destino = reverse("perfil")
        respuesta = self.client.post(
            reverse("login"), {"username": "carlos", "password": "ClaveSegura#2026", "next": destino}
        )
        self.assertRedirects(respuesta, destino)

    def test_login_no_redirige_a_sitios_externos(self):
        respuesta = self.client.post(
            reverse("login"),
            {"username": "carlos", "password": "ClaveSegura#2026", "next": "https://sitio-malicioso.example/"},
        )
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_logout_solo_acepta_post(self):
        self.client.force_login(self.usuario)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)
        respuesta = self.client.post(reverse("logout"))
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertEqual(self.client.get(reverse("perfil")).status_code, 302)

    def test_nueva_mascota_exige_sesion(self):
        respuesta = self.client.get(reverse("nueva_mascota"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)


class RolesTests(TestCase):
    def setUp(self):
        self.cliente_rol, self.admin_rol = crear_roles()
        self.cliente = User.objects.create_user("cliente", "c@correo.example", "ClaveSegura#2026")
        self.cliente.groups.add(self.cliente_rol)
        self.admin = User.objects.create_user("admin1", "a@correo.example", "ClaveSegura#2026", is_staff=True)
        self.admin.groups.add(self.admin_rol)

    def test_crear_roles_es_idempotente(self):
        crear_roles()
        crear_roles()
        self.assertEqual(Group.objects.filter(name__in=[ROL_CLIENTE, ROL_ADMINISTRADOR]).count(), 2)

    def test_es_administrador(self):
        self.assertTrue(es_administrador(self.admin))
        self.assertFalse(es_administrador(self.cliente))

    def test_cliente_no_puede_inicializar_datos(self):
        self.client.force_login(self.cliente)
        respuesta = self.client.get(reverse("inicializar"))
        self.assertRedirects(respuesta, reverse("inicio"))

    def test_administrador_si_puede_inicializar_datos(self):
        self.client.force_login(self.admin)
        respuesta = self.client.get(reverse("inicializar"))
        self.assertRedirects(respuesta, reverse("lista_productos"))

    def test_cliente_no_entra_al_panel_de_administracion(self):
        self.client.force_login(self.cliente)
        respuesta = self.client.get("/admin/app_catalogo/producto/")
        self.assertEqual(respuesta.status_code, 302)

    def test_administrador_gestiona_inventario_en_el_panel(self):
        self.client.force_login(self.admin)
        respuesta = self.client.get("/admin/app_catalogo/producto/")
        self.assertEqual(respuesta.status_code, 200)


class BrevoBackendTests(TestCase):
    def test_envia_el_correo_a_la_api_de_brevo(self):
        import json

        from django.core.mail import EmailMultiAlternatives
        from django.test import override_settings

        respuesta = mock.MagicMock()
        respuesta.status = 201
        respuesta.__enter__.return_value = respuesta

        with override_settings(
            EMAIL_BACKEND="app_usuarios.correo_brevo.BrevoEmailBackend", BREVO_API_KEY="clave-de-prueba"
        ), mock.patch("urllib.request.urlopen", return_value=respuesta) as abrir:
            mensaje = EmailMultiAlternatives(
                "Asunto", "Texto", "Patitas del Valle <tienda@correo.example>", ["cliente@correo.example"]
            )
            mensaje.attach_alternative("<b>Hola</b>", "text/html")
            self.assertEqual(mensaje.send(), 1)

        peticion = abrir.call_args[0][0]
        self.assertEqual(peticion.full_url, "https://api.brevo.com/v3/smtp/email")
        self.assertEqual(peticion.get_header("Api-key"), "clave-de-prueba")
        datos = json.loads(peticion.data)
        self.assertEqual(datos["sender"], {"email": "tienda@correo.example", "name": "Patitas del Valle"})
        self.assertEqual(datos["to"], [{"email": "cliente@correo.example"}])
        self.assertEqual(datos["htmlContent"], "<b>Hola</b>")
