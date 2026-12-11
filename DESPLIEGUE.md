# Despliegue de Patitas del Valle (cuaderno 11: Render + Neon + GitHub)

## Valores para Render
| Campo | Valor |
|---|---|
| Name | patitas-su-nombre |
| Branch | main |
| Region | Cercana a la de Neon (EE. UU. Este) |
| Root Directory | (vacío) |
| Build Command | `bash build.sh` |
| Start Command | `python -m gunicorn pr_patitas.wsgi:application` |
| Instance Type | Free |

## Variables de entorno (Render → Environment)
| Variable | Valor |
|---|---|
| DATABASE_URL | Cadena de conexión de Neon (sin `-pooler`, con `sslmode=require`) |
| SECRET_KEY | Botón Generate |
| DEBUG | False |
| WEB_CONCURRENCY | 2 |
| DJANGO_SUPERUSER_USERNAME | admin_patitas |
| DJANGO_SUPERUSER_EMAIL | admin@correo.example |
| DJANGO_SUPERUSER_PASSWORD | Una clave larga y exclusiva |

## Orden de trabajo
1. `python revisar_despliegue.py` → sin ningún FALTA.
2. `git init`, `git add .`, `git commit`, `git push` a un repositorio vacío en GitHub.
3. Crear la base en Neon y copiar la cadena de conexión.
4. Crear el Web Service en Render con los valores de arriba.
5. Entrar a `/admin/` y luego a `/catalogo/inicializar/` para cargar los datos de ejemplo.
6. `python verificar_sitio.py https://patitas-su-nombre.onrender.com` → 8 pasaron.
7. Guardar `revision_despliegue.csv` y `verificacion_sitio.csv` como evidencia.
