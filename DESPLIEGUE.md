# Despliegue de Patitas del Valle

Esta guia describe el despliegue del proyecto Django con GitHub, Render y Neon.

## 1. Preparar el proyecto

Desde la carpeta que contiene el archivo manage.py, ejecute:

python revisar_despliegue.py

El resultado debe indicar que no existen revisiones con el estado FALTA. El programa genera el archivo revision_despliegue.csv con la evidencia de la revision previa.

Antes de continuar, confirme que el archivo .gitignore excluye db.sqlite3, .env, venv, __pycache__ y staticfiles.

## 2. Subir el proyecto a GitHub

Ejecute los siguientes comandos:

git init
git add .
git commit -m "Preparar despliegue"
git branch -M main
git remote add origin https://github.com/USUARIO/REPOSITORIO.git
git push -u origin main

La rama principal debe llamarse main y los archivos sensibles no deben estar incluidos en el repositorio.

## 3. Crear la base de datos en Neon

1. Cree un proyecto y una base de datos en Neon.
2. Seleccione una region cercana a la aplicacion de Render.
3. Copie la cadena de conexion.

Utilice la cadena sin el segmento -pooler y asegurese de que incluya sslmode=require.

Ejemplo:

postgresql://usuario:clave@host/neondb?sslmode=require

## 4. Crear el servicio web en Render

1. Cree un Web Service y conectelo al repositorio de GitHub.
2. Seleccione la rama main.
3. Deje vacio el campo Root Directory.
4. Use las siguientes configuraciones.

Nombre del servicio: patitas-su-nombre

Region: cercana a la region de Neon

Tipo de instancia: Free

Comando de compilacion:
bash build.sh

Comando de inicio:
python -m gunicorn pr_patitas.wsgi:application

## 5. Configurar las variables de entorno

Agregue las siguientes variables en Environment de Render:

DATABASE_URL
Cadena de conexion completa de Neon.

SECRET_KEY
Genere una clave segura con el boton Generate.

DEBUG
False

WEB_CONCURRENCY
2

DJANGO_SUPERUSER_USERNAME
admin_patitas

DJANGO_SUPERUSER_EMAIL
admin@correo.example

DJANGO_SUPERUSER_PASSWORD
Una clave larga y exclusiva.

No coloque secretos directamente en el codigo fuente.

## 6. Inicializar el sitio

Cuando Render termine el despliegue:

1. Ingrese al panel administrativo en:
https://patitas-su-nombre.onrender.com/admin/

2. Inicie sesion con el superusuario configurado.
3. Abra:
https://patitas-su-nombre.onrender.com/catalogo/inicializar/

4. Si lo necesita, use Cargar datos de ejemplo.

La primera visita puede tardar hasta un minuto si el servicio gratuito estaba detenido.

## 7. Verificar el sitio publicado

Ejecute:

python verificar_sitio.py https://patitas-su-nombre.onrender.com

El script comprueba las siguientes rutas:

1. /: pagina de inicio.
2. /catalogo/: catalogo de productos.
3. /catalogo/servicios/: lista de servicios.
4. /usuarios/login/: formulario de ingreso.
5. /admin/login/: ingreso administrativo.
6. /static/css/patitas.css: archivo estatico con WhiteNoise.
7. /tienda/mis-pedidos/: debe redirigir al ingreso sin sesion.
8. /esta-ruta-no-existe/: debe mostrar la pagina 404 propia.

La comprobacion genera el archivo verificacion_sitio.csv.

## 8. Evidencias

Para la entrega, conserve los siguientes archivos y capturas:

1. revision_despliegue.csv
2. verificacion_sitio.csv
3. Captura del servicio activo en Render.
4. Captura de la base de datos en Neon.
5. Captura del sitio publicado.
6. Captura del panel administrativo.

## 9. Direcciones utiles

Sitio publico:
/

Catalogo:
/catalogo/

Servicios:
/catalogo/servicios/

Inicio de sesion:
/usuarios/login/

Administracion:
/admin/

Inicializacion de datos:
/catalogo/inicializar/
