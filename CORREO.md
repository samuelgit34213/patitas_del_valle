# Correo de confirmación de cuenta

Al registrarse, la persona escribe su correo **dos veces**. El sistema crea la cuenta **inactiva** y le envía
un mensaje con un enlace. Solo después de abrir el enlace puede iniciar sesión.
Si no le llegó, en la pantalla de ingreso aparece el botón **Reenviar correo de confirmación**.

El enlace vence a los 3 días. Si el correo no se puede enviar, el registro se deshace para que pueda intentarlo de nuevo.

## Opción 1 · Solo probar en su computador (sin configurar nada)
Sin variables de entorno el correo **se imprime en la terminal** donde corre `python manage.py runserver`.
Copie el enlace `http://127.0.0.1:8000/usuarios/confirmar/...` y péguelo en el navegador.

## Opción 2 · Gmail en su computador (llega a la bandeja real)
1. En su cuenta de Google active la verificación en dos pasos y cree una **contraseña de aplicación**.
2. En PowerShell, antes de `runserver`:
```powershell
$env:EMAIL_HOST="smtp.gmail.com"
$env:EMAIL_PORT="587"
$env:EMAIL_HOST_USER="su_correo@gmail.com"
$env:EMAIL_HOST_PASSWORD="la_contraseña_de_aplicación"
$env:DEFAULT_FROM_EMAIL="Patitas del Valle <su_correo@gmail.com>"
python manage.py runserver
```
Esas variables solo viven en esa ventana de la terminal. Nunca las escriba en el código ni las suba a GitHub.

## Opción 3 · En Render gratuito (Brevo, por API HTTPS)
Render gratuito **bloquea** los puertos SMTP 25, 465 y 587, así que Gmail por SMTP no funciona allí.
Se usa la API de Brevo, que viaja por HTTPS.
1. Cree una cuenta gratis en brevo.com y verifique su correo remitente (*Senders*).
2. Cree una clave de API (*SMTP & API → API Keys*).
3. En Render → *Environment* agregue:

| Variable | Valor |
|---|---|
| `BREVO_API_KEY` | La clave de API de Brevo |
| `DEFAULT_FROM_EMAIL` | `Patitas del Valle <su_correo_verificado@...>` (debe ser el remitente verificado en Brevo) |

4. Guarde: Render vuelve a desplegar. Regístrese con un correo real y revise también la carpeta de spam.

Sin estas variables, en Render el correo solo aparece en **Logs** y los clientes no lo reciben.

## Recuperación de contraseña
En la pantalla de ingreso, el enlace **¿Olvidó su contraseña?** lleva a `/usuarios/recuperar/`.
La persona escribe su correo y le llega un mensaje con un botón para crear una contraseña nueva
(el enlace vence a los 3 días y solo sirve una vez). Usa la misma configuración de correo de arriba.

- Por seguridad, la página siempre dice «Revise su correo», exista o no el correo escrito.
- Solo reciben el mensaje las cuentas ya confirmadas.
- Si el envío falla, no se muestra en pantalla: en los **Logs** de Render aparece
  `Failed to send password reset email`. Revise ahí `BREVO_API_KEY` y `DEFAULT_FROM_EMAIL`.
