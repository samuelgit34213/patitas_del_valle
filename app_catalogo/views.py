from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from app_usuarios.permisos import crear_roles, solo_administradores

from .models import Categoria, Producto, Servicio


def lista_productos(request):
    productos = Producto.objects.filter(disponible=True).select_related("categoria")
    categorias = Categoria.objects.all()

    categoria_id = request.GET.get("categoria", "")
    busqueda = request.GET.get("q", "").strip()
    orden = request.GET.get("orden", "")

    if categoria_id.isdigit():
        productos = productos.filter(categoria_id=int(categoria_id))
    if busqueda:
        productos = productos.filter(nombre__icontains=busqueda)

    if orden == "precio_asc":
        productos = productos.order_by("precio", "nombre")
    elif orden == "precio_desc":
        productos = productos.order_by("-precio", "nombre")

    contexto = {
        "productos": productos,
        "categorias": categorias,
        "categoria_id": categoria_id,
        "busqueda": busqueda,
        "orden": orden,
    }
    return render(request, "app_catalogo/productos.html", contexto)


def detalle_producto(request, id):
    producto = get_object_or_404(Producto, id=id, disponible=True)
    relacionados = (
        Producto.objects.filter(disponible=True, categoria=producto.categoria)
        .exclude(id=producto.id)
        .select_related("categoria")[:4]
    )
    return render(
        request,
        "app_catalogo/producto_detalle.html",
        {"producto": producto, "relacionados": relacionados},
    )


def lista_servicios(request):
    servicios = Servicio.objects.filter(activo=True)
    tipo = request.GET.get("tipo", "").upper()
    tipos_validos = {codigo for codigo, _ in Servicio.TIPOS}
    if tipo in tipos_validos:
        servicios = servicios.filter(tipo=tipo)
    else:
        tipo = ""

    contexto = {
        "servicios": servicios,
        "tipos_servicio": Servicio.TIPOS,
        "tipo_activo": tipo,
    }
    return render(request, "app_catalogo/servicios.html", contexto)


@login_required
@solo_administradores
def inicializar(request):
    """Carga datos de ejemplo (categorías, productos y servicios) y crea los roles.

    Es seguro ejecutarla varias veces: usa get_or_create, así que no duplica registros.
    """
    crear_roles()

    categorias = {}
    for nombre, descripcion in [
        ("Alimento", "Concentrados, comida húmeda y snacks saludables para perros y gatos"),
        ("Juguetes", "Diversión interactiva, mordedores y rascadores para todas las edades"),
        ("Accesorios", "Collares, pecheras, camas ergonómicas y comederos"),
        ("Higiene", "Shampoo dermatológico, cepillos, arenas y cuidado diario"),
        ("Salud y Bienestar", "Suplementos, antipulgas y cuidado preventivo"),
    ]:
        categoria, _ = Categoria.objects.get_or_create(nombre=nombre, defaults={"descripcion": descripcion})
        categorias[nombre] = categoria

    productos = [
        ("Concentrado adulto raza mediana 8 kg", "Alimento", 135000, 25, "Alimento completo y balanceado para perros adultos."),
        ("Concentrado gatito 3 kg", "Alimento", 78000, 18, "Nutrición para el crecimiento de gatos hasta el año."),
        ("Snacks dentales para perro", "Alimento", 24000, 40, "Ayudan a la limpieza dental mientras mastican."),
        ("Alimento húmedo salmón para gato (Pack × 6)", "Alimento", 34000, 28, "Trozos en salsa natural ricos en omega 3 para un pelaje brillante."),
        ("Galletas horneadas de avena y calabaza", "Alimento", 19000, 45, "Snacks artesanales 100% naturales sin conservantes para premiar a su perro."),
        ("Pelota de caucho resistente", "Juguetes", 15000, 60, "Ideal para juego de buscar y morder."),
        ("Rascador de cartón para gato", "Juguetes", 32000, 3, "Cuida los muebles y entretiene a su gato."),
        ("Cuerda para morder", "Juguetes", 12000, 0, "Algodón trenzado para perros pequeños y medianos."),
        ("Juguete interactivo dispensador de premios", "Juguetes", 46000, 14, "Estimula la mente y reduce la ansiedad por separación mientras juega."),
        ("Varita con plumas y cascabel para gato", "Juguetes", 18000, 24, "Despierta el instinto cazador de su felino con juego seguro en casa."),
        ("Collar ajustable con placa", "Accesorios", 28000, 35, "Collar de nailon con espacio para datos de contacto."),
        ("Correa retráctil 5 metros", "Accesorios", 54000, 12, "Libertad de movimiento con control en el paseo."),
        ("Cama acolchada mediana", "Accesorios", 98000, 4, "Cama lavable, suave y antideslizante."),
        ("Pechera ergonómica reflectiva", "Accesorios", 64000, 16, "Distribuye la presión sin lastimar el cuello y mejora la visibilidad nocturna."),
        ("Comedero doble elevado en acero inoxidable", "Accesorios", 72000, 9, "Base antideslizante que favorece una postura cómoda al comer y beber."),
        ("Shampoo hipoalergénico 500 ml", "Higiene", 36000, 22, "Para pieles sensibles, uso en perros y gatos."),
        ("Cepillo desenredante", "Higiene", 21000, 30, "Elimina nudos y pelo muerto sin lastimar."),
        ("Arena sanitaria 10 kg", "Higiene", 42000, 15, "Alta absorción y control de olores."),
        ("Toallitas húmedas hipoalergénicas × 80", "Higiene", 22000, 32, "Limpieza rápida de patitas, pelaje y contorno de ojos sin alcohol."),
        ("Suplemento Omega 3 piel y pelaje", "Salud y Bienestar", 58000, 19, "Aceite de salmón puro que fortalece articulaciones, defensas y brillo del pelo."),
        ("Pipeta antipulgas y garrapatas", "Salud y Bienestar", 49000, 25, "Protección mensual efectiva contra pulgas, garrapatas y ácaros."),
        ("Gel dental enzimático + dedal", "Salud y Bienestar", 31000, 20, "Previene el sarro y mantiene el aliento fresco sin necesidad de enjuague."),
    ]
    for nombre, categoria, precio, stock, descripcion in productos:
        Producto.objects.get_or_create(
            nombre=nombre,
            defaults={
                "categoria": categorias[categoria],
                "precio": precio,
                "stock": stock,
                "descripcion": descripcion,
            },
        )

    servicios = [
        ("Baño y corte canino", "PELUQUERIA", 65000, 90, "Baño, secado, corte de pelo y de uñas."),
        ("Baño higiénico para gatos", "PELUQUERIA", 55000, 60, "Baño suave y secado con manejo tranquilo."),
        ("Spa relajante con aromaterapia canina", "PELUQUERIA", 85000, 90, "Baño hidratante con avena, masaje relajante, limpieza de oídos y corte de uñas."),
        ("Corte de uñas, limpieza de oídos y glándulas", "PELUQUERIA", 30000, 30, "Mantenimiento higiénico rápido y sin estrés entre baños completos."),
        ("Consulta veterinaria general", "VETERINARIA", 70000, 30, "Revisión completa y orientación al propietario."),
        ("Vacunación y desparasitación", "VETERINARIA", 60000, 30, "Aplicación según el esquema recomendado por el médico."),
        ("Profilaxis dental y revisión oral", "VETERINARIA", 140000, 60, "Valoración odontológica y limpieza preventiva para encías y dientes sanos."),
        ("Paseo de una hora", "PASEO", 25000, 60, "Paseo supervisado por zonas verdes cercanas."),
        ("Paseo ecológico grupal (2 horas)", "PASEO", 42000, 120, "Recorrido guiado por parques de Cali con hidratación y fotos en tiempo real."),
    ]
    for nombre, tipo, precio, duracion, descripcion in servicios:
        Servicio.objects.get_or_create(
            nombre=nombre,
            defaults={"tipo": tipo, "precio": precio, "duracion_minutos": duracion, "descripcion": descripcion},
        )

    messages.success(request, "Datos de ejemplo cargados y roles creados correctamente.")
    return redirect("lista_productos")
