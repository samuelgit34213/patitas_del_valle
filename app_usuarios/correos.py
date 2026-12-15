"""Codigo de usuarios, perfiles y mascotas."""

from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


def enviar_confirmacion(request, usuario):
    """Envía al correo del usuario el enlace para confirmar su cuenta.

    Lanza una excepción si el correo no se pudo enviar (la vista la captura).
    """
    uid = urlsafe_base64_encode(force_bytes(usuario.pk))
    token = default_token_generator.make_token(usuario)
    enlace = request.build_absolute_uri(reverse("confirmar_correo", args=[uid, token]))

    contexto = {"usuario": usuario, "enlace": enlace}
    texto = render_to_string("emails/confirmar_cuenta.txt", contexto)
    html = render_to_string("emails/confirmar_cuenta.html", contexto)

    mensaje = EmailMultiAlternatives(
        subject="Confirme su cuenta en Patitas del Valle",
        body=texto,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[usuario.email],
    )
    mensaje.attach_alternative(html, "text/html")
    mensaje.send(fail_silently=False)
