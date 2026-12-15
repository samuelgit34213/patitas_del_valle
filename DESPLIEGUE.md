# 🚀 Despliegue de Patitas del Valle

> **Cuaderno 11 · GitHub + Neon + Render**  
> Guía rápida para publicar el proyecto Django en internet.

---

## 📌 Vista general

```mermaid
flowchart LR
    A[💻 Código] -->|git push| B[🐙 GitHub]
    B -->|Build y deploy| C[🌐 Render]
    C -->|DATABASE_URL| D[(🐘 Neon PostgreSQL)]

    C --> E[✅ Sitio público]
    C --> F[🛠️ Django Admin]
```

| Componente | Servicio | Función |
|---|---|---|
| Código fuente | **GitHub** | Guarda y entrega las versiones del proyecto |
| Aplicación web | **Render** | Ejecuta Django y entrega el sitio |
| Base de datos | **Neon** | Almacena usuarios, productos y pedidos |

---

## 1️⃣ Antes de subir

Ejecute desde la carpeta que contiene `manage.py`:

```powershell
python revisar_despliegue.py
```

Debe terminar sin ningún resultado **FALTA**. El script también genera:

- 📄 `revision_despliegue.csv`
- ✅ Una revisión previa de dependencias, archivos, Git y configuración de Django

> ⚠️ También revise que `db.sqlite3`, `.env`, `venv` y `staticfiles` estén excluidos por `.gitignore`.

---

## 2️⃣ Subir el proyecto a GitHub

```powershell
git init
git add .
git commit -m "Preparar despliegue"
git branch -M main
git remote add origin https://github.com/USUARIO/REPOSITORIO.git
git push -u origin main
```

| Revisión | Resultado esperado |
|---|---|
| Rama | `main` |
| Archivos sensibles | No deben aparecer en Git |
| Carpeta del proyecto | Contiene `manage.py` |

---

## 3️⃣ Crear la base de datos en Neon

1. Cree un proyecto y una base de datos en **Neon**.
2. Seleccione una región cercana a la aplicación.
3. Copie la cadena de conexión.

> 🔑 Use la cadena **sin `-pooler`** y agregue `sslmode=require` si no aparece.

Ejemplo de formato:

```text
postgresql://usuario:clave@host/neondb?sslmode=require
```

---

## 4️⃣ Crear el servicio en Render

En Render, cree un **Web Service** conectado al repositorio de GitHub.

| Campo | Configuración |
|---|---|
| Name | `patitas-su-nombre` |
| Branch | `main` |
| Region | Cercana a la región de Neon |
| Root Directory | Vacío |
| Build Command | `bash build.sh` |
| Start Command | `python -m gunicorn pr_patitas.wsgi:application` |
| Instance Type | `Free` |

### Variables de entorno

| Variable | Valor |
|---|---|
| `DATABASE_URL` | Cadena de conexión completa de Neon |
| `SECRET_KEY` | Pulse **Generate** para crear una clave segura |
| `DEBUG` | `False` |
| `WEB_CONCURRENCY` | `2` |
| `DJANGO_SUPERUSER_USERNAME` | `admin_patitas` |
| `DJANGO_SUPERUSER_EMAIL` | `admin@correo.example` |
| `DJANGO_SUPERUSER_PASSWORD` | Una clave larga y exclusiva |

---

## 5️⃣ Inicializar el sitio

Después de que el despliegue termine:

1. Abra `https://patitas-su-nombre.onrender.com/admin/`
2. Inicie sesión con el superusuario.
3. Abra `https://patitas-su-nombre.onrender.com/catalogo/inicializar/`
4. Use **Cargar datos de ejemplo** si desea poblar el catálogo.

---

## 6️⃣ Verificar el sitio publicado

Ejecute:

```powershell
python verificar_sitio.py https://patitas-su-nombre.onrender.com
```

### Pruebas incluidas

| Estado | Ruta comprobada |
|---|---|
| `200` | Inicio, catálogo y servicios |
| `200` | Inicio de sesión y panel administrativo |
| `200` | Archivo CSS servido por WhiteNoise |
| `302` | Acceso protegido sin sesión |
| `404` | Página de error propia |

La primera visita puede tardar hasta un minuto si el servicio gratuito estaba detenido.

---

## 📦 Evidencias para entregar

Guarde estos archivos junto a los resultados del despliegue:

- [ ] `revision_despliegue.csv`
- [ ] `verificacion_sitio.csv`
- [ ] Captura del servicio activo en Render
- [ ] Captura de la base de datos en Neon
- [ ] Captura del sitio y del panel de administración

---

## 🧭 Rutas útiles

| Función | Dirección |
|---|---|
| Sitio público | `/` |
| Catálogo | `/catalogo/` |
| Servicios | `/catalogo/servicios/` |
| Inicio de sesión | `/usuarios/login/` |
| Administración | `/admin/` |
| Inicializar datos | `/catalogo/inicializar/` |
