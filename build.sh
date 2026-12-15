#!/usr/bin/env bash
set -o errexit

# Instala las dependencias necesarias para ejecutar Django.
pip install -r requirements.txt

# Reune los archivos estaticos para que puedan servirse en produccion.
python manage.py collectstatic --no-input

# Aplica los cambios pendientes de la base de datos.
python manage.py migrate

# Crea el superusuario solo si las variables de entorno estan configuradas.
python manage.py createsuperuser --no-input || true
