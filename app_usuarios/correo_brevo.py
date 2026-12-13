"""Envío de correos por la API HTTPS de Brevo (puerto 443).

Sirve en servicios gratuitos como Render, que bloquean los puertos SMTP 25, 465 y 587.
No necesita paquetes extra: usa solo la biblioteca estándar de Python.
"""
import json
import urllib.error
import urllib.request
from email.utils import parseaddr

from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend


class BrevoEmailBackend(BaseEmailBackend):
    url = "https://api.brevo.com/v3/smtp/email"

    def send_messages(self, email_messages):
        enviados = 0
        for mensaje in email_messages:
            if self._enviar(mensaje):
                enviados += 1
        return enviados

    def _enviar(self, mensaje):
        nombre, correo = parseaddr(mensaje.from_email or settings.DEFAULT_FROM_EMAIL)
        remitente = {"email": correo}
        if nombre:
            remitente["name"] = nombre

        datos = {
            "sender": remitente,
            "to": [{"email": destinatario} for destinatario in mensaje.to],
            "subject": mensaje.subject,
            "textContent": mensaje.body,
        }
        for contenido, tipo in getattr(mensaje, "alternatives", []):
            if tipo == "text/html":
                datos["htmlContent"] = contenido

        peticion = urllib.request.Request(
            self.url,
            data=json.dumps(datos).encode("utf-8"),
            headers={
                "api-key": settings.BREVO_API_KEY,
                "content-type": "application/json",
                "accept": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(peticion, timeout=15) as respuesta:
                return 200 <= respuesta.status < 300
        except (urllib.error.URLError, TimeoutError):
            if not self.fail_silently:
                raise
            return False
