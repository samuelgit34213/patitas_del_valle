"""Codigo de usuarios, perfiles y mascotas."""

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth import views as vistas_auth
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.db.models import Count
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.encoding import force_str
from django.utils.http import url_has_allowed_host_and_scheme, urlsafe_base64_decode
from django.views.decorators.http import require_POST

from .correos import enviar_confirmacion
from .models import Mascota, Perfil
from .permisos import crear_roles

CAMPOS_REGISTRO = ("username", "first_name", "last_name", "email", "email2", "telefono", "direccion", "barrio")


def validar_registro(datos, password, password2):
    """Devuelve una lista con los mensajes de error (vacía si todo está bien)."""
    errores = []

    if not datos["username"]:
        errores.append("El nombre de usuario es obligatorio.")
    elif len(datos["username"]) > 150:
        errores.append("El nombre de usuario no puede superar los 150 caracteres.")
    elif User.objects.filter(username__iexact=datos["username"]).exists():
        errores.append("Ese nombre de usuario ya está en uso.")

    if not datos["first_name"]:
        errores.append("El nombre es obligatorio.")
    elif len(datos["first_name"]) < 2:
        errores.append("El nombre debe tener al menos 2 letras.")

    correo = datos["email"]
    if "@" not in correo or "." not in correo.split("@")[-1]:
        errores.append("El correo electrónico no es válido.")
    elif User.objects.filter(email__iexact=correo).exists():
        errores.append("Ya existe una cuenta con ese correo electrónico.")
    elif correo.lower() != datos["email2"].lower():
        errores.append("Los correos electrónicos no coinciden.")

    if datos["telefono"]:
        if not datos["telefono"].isdigit():
            errores.append("El teléfono debe contener solo números.")
        elif len(datos["telefono"]) != 10:
            errores.append("El teléfono debe tener 10 dígitos.")

    if password != password2:
        errores.append("Las contraseñas no coinciden.")
    else:
        try:
            validate_password(password)
        except ValidationError as error:
            errores.extend(error.messages)

    return errores


def registro(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    errores = []
    datos = {}

    if request.method == "POST":
        datos = {campo: request.POST.get(campo, "").strip() for campo in CAMPOS_REGISTRO}
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")
        errores = validar_registro(datos, password, password2)

        if not errores:
            usuario = User.objects.create_user(
                username=datos["username"],
                email=datos["email"],
                password=password,
                first_name=datos["first_name"],
                last_name=datos["last_name"],
                is_active=False,  # se activa al confirmar el correo
            )
            Perfil.objects.create(
                usuario=usuario,
                telefono=datos["telefono"],
                direccion=datos["direccion"],
                barrio=datos["barrio"],
            )
            cliente, _ = crear_roles()
            usuario.groups.add(cliente)

            try:
                enviar_confirmacion(request, usuario)
            except Exception:
                # Si el correo no sale, se deshace el registro para que pueda intentarlo de nuevo.
                usuario.delete()
                errores.append(
                    "No pudimos enviar el correo de confirmación. Verifique que el correo esté bien escrito e intente de nuevo."
                )
            else:
                messages.success(
                    request,
                    f"¡Cuenta creada! Le enviamos un correo a {usuario.email}. "
                    "Ábralo y pulse el enlace para confirmar su cuenta (revise también la carpeta de spam).",
                )
                return redirect("login")

    return render(request, "app_usuarios/registro.html", {"errores": errores, "datos": datos})


def iniciar_sesion(request):
    if request.user.is_authenticated:
        return redirect("inicio")

    siguiente = request.POST.get("next") or request.GET.get("next", "")
    error = None
    pendiente = False

    if request.method == "POST":
        nombre = request.POST.get("username", "").strip()
        clave = request.POST.get("password", "")
        usuario = authenticate(request, username=nombre, password=clave)

        if usuario is not None:
            login(request, usuario)
            messages.success(request, f"Hola de nuevo, {usuario.first_name or usuario.username}.")
            destino_seguro = url_has_allowed_host_and_scheme(
                siguiente, allowed_hosts={request.get_host()}, require_https=request.is_secure()
            )
            if siguiente and destino_seguro:
                return redirect(siguiente)
            return redirect("inicio")

        # authenticate() devuelve None también para cuentas sin confirmar; se distingue aquí.
        sin_confirmar = User.objects.filter(username__iexact=nombre, is_active=False).first()
        if sin_confirmar is not None and sin_confirmar.check_password(clave):
            pendiente = True
            if "reenviar" in request.POST:
                try:
                    enviar_confirmacion(request, sin_confirmar)
                    messages.success(request, f"Le enviamos de nuevo el correo de confirmación a {sin_confirmar.email}.")
                except Exception:
                    error = "No pudimos enviar el correo en este momento. Intente de nuevo en unos minutos."
            else:
                error = (
                    "Su cuenta aún no está confirmada. Abra el correo que le enviamos y pulse el enlace "
                    "(revise también la carpeta de spam)."
                )
        else:
            error = "Usuario o contraseña incorrectos."

    contexto = {"error": error, "siguiente": siguiente, "pendiente": pendiente}
    return render(request, "app_usuarios/login.html", contexto)


def confirmar_correo(request, uidb64, token):
    """Activa la cuenta cuando la persona abre el enlace que llegó a su correo."""
    try:
        usuario = User.objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        usuario = None

    if usuario is not None and default_token_generator.check_token(usuario, token):
        if usuario.is_active:
            messages.info(request, "Su cuenta ya estaba confirmada. Puede iniciar sesión.")
        else:
            usuario.is_active = True
            usuario.save(update_fields=["is_active"])
            messages.success(request, "¡Correo confirmado! Su cuenta está activa. Ya puede iniciar sesión.")
    else:
        messages.error(
            request,
            "El enlace no es válido o ya venció. Si ya confirmó su cuenta, inicie sesión; "
            "si no, ingrese para pedir un nuevo correo.",
        )
    return redirect("login")


@require_POST
def cerrar_sesion(request):
    logout(request)
    messages.info(request, "Su sesión se cerró correctamente.")
    return redirect("inicio")


@login_required
def perfil(request):
    perfil_cliente, _ = Perfil.objects.get_or_create(usuario=request.user)
    mascotas = Mascota.objects.filter(propietario=request.user)
    return render(request, "app_usuarios/perfil.html", {"perfil": perfil_cliente, "mascotas": mascotas})


@login_required
def nueva_mascota(request):
    errores = []
    datos = {}

    if request.method == "POST":
        datos = {campo: request.POST.get(campo, "").strip() for campo in ("nombre", "especie", "raza", "edad_anios")}
        especies_validas = [codigo for codigo, _ in Mascota.ESPECIES]

        if not datos["nombre"]:
            errores.append("El nombre de la mascota es obligatorio.")
        if datos["especie"] not in especies_validas:
            errores.append("Seleccione una especie válida.")
        if not datos["edad_anios"].isdigit() or int(datos["edad_anios"]) > 40:
            errores.append("La edad debe ser un número entero entre 0 y 40.")

        if not errores:
            Mascota.objects.create(
                propietario=request.user,
                nombre=datos["nombre"],
                especie=datos["especie"],
                raza=datos["raza"],
                edad_anios=int(datos["edad_anios"]),
            )
            messages.success(request, f"{datos['nombre']} fue registrado(a) correctamente.")
            return redirect("mis_mascotas")

    return render(
        request,
        "app_usuarios/mascota_form.html",
        {"errores": errores, "datos": datos, "especies": Mascota.ESPECIES},
    )


@login_required
def mis_mascotas(request):
    """Lista las mascotas del usuario con la sesión iniciada (y solo las suyas)."""
    mascotas = (
        Mascota.objects.filter(propietario=request.user).annotate(total_citas=Count("cita")).order_by("nombre")
    )
    return render(request, "app_usuarios/mis_mascotas.html", {"mascotas": mascotas})


# ---------- Recuperación de contraseña (vistas de Django con nuestras plantillas) ----------
class RecuperarPasswordView(vistas_auth.PasswordResetView):
    """Pide el correo y envía el enlace para escribir una contraseña nueva."""

    template_name = "app_usuarios/recuperar_password.html"
    email_template_name = "emails/restablecer_password.txt"
    html_email_template_name = "emails/restablecer_password.html"
    subject_template_name = "emails/restablecer_asunto.txt"
    success_url = reverse_lazy("recuperar_password_enviado")
    # Nota: si el envío falla, Django no lo muestra en pantalla (para no revelar qué correos existen);
    # el error queda registrado en los logs con el texto «Failed to send password reset email».


class RestablecerPasswordView(vistas_auth.PasswordResetConfirmView):
    """Formulario para escribir la contraseña nueva (se abre desde el enlace del correo)."""

    template_name = "app_usuarios/restablecer_password.html"
    success_url = reverse_lazy("restablecer_password_completo")
