"""Codigo de catalogo de productos y servicios."""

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

    if categoria_id.isdigit():
        productos = productos.filter(categoria_id=int(categoria_id))
    if busqueda:
        productos = productos.filter(nombre__icontains=busqueda)

    contexto = {
        "productos": productos,
        "categorias": categorias,
        "categoria_id": categoria_id,
        "busqueda": busqueda,
    }
    return render(request, "app_catalogo/productos.html", contexto)


def detalle_producto(request, id):
    producto = get_object_or_404(Producto, id=id, disponible=True)
    return render(request, "app_catalogo/producto_detalle.html", {"producto": producto})


def lista_servicios(request):
    servicios = Servicio.objects.filter(activo=True)
    return render(request, "app_catalogo/servicios.html", {"servicios": servicios})


@login_required
@solo_administradores
def inicializar(request):
    """Carga datos de ejemplo (categorías, productos y servicios) y crea los roles.

    Es seguro ejecutarla varias veces: usa get_or_create, así que no duplica registros.
    """
    crear_roles()

    categorias = {}
    for nombre, descripcion in [
        ("Alimento", "Concentrados y snacks para perros y gatos"),
        ("Juguetes", "Diversión para todas las edades"),
        ("Accesorios", "Collares, correas, camas y transportadoras"),
        ("Higiene", "Shampoo, cepillos y cuidado diario"),
        ("Salud", "Vitaminas, suplementos y control de parásitos"),
    ]:
        categoria, _ = Categoria.objects.get_or_create(nombre=nombre, defaults={"descripcion": descripcion})
        categorias[nombre] = categoria

    productos = [
        ("Concentrado adulto raza mediana 8 kg", "Alimento", 135000, 25, "Alimento completo y balanceado para perros adultos."),
        ("Concentrado gatito 3 kg", "Alimento", 78000, 18, "Nutrición para el crecimiento de gatos hasta el año."),
        ("Snacks dentales para perro", "Alimento", 24000, 40, "Ayudan a la limpieza dental mientras mastican."),
        ("Pelota de caucho resistente", "Juguetes", 15000, 60, "Ideal para juego de buscar y morder."),
        ("Rascador de cartón para gato", "Juguetes", 32000, 3, "Cuida los muebles y entretiene a su gato."),
        ("Cuerda para morder", "Juguetes", 12000, 0, "Algodón trenzado para perros pequeños y medianos."),
        ("Collar ajustable con placa", "Accesorios", 28000, 35, "Collar de nailon con espacio para datos de contacto."),
        ("Correa retráctil 5 metros", "Accesorios", 54000, 12, "Libertad de movimiento con control en el paseo."),
        ("Cama acolchada mediana", "Accesorios", 98000, 4, "Cama lavable, suave y antideslizante."),
        ("Shampoo hipoalergénico 500 ml", "Higiene", 36000, 22, "Para pieles sensibles, uso en perros y gatos."),
        ("Cepillo desenredante", "Higiene", 21000, 30, "Elimina nudos y pelo muerto sin lastimar."),
        ("Arena sanitaria 10 kg", "Higiene", 42000, 15, "Alta absorción y control de olores."),
        ("Concentrado cachorro 4 kg", "Alimento", 89000, 20, "Fórmula con DHA para el desarrollo de cachorros."),
        ("Comida húmeda para gato x12 latas", "Alimento", 48000, 14, "Paté suave de pollo y atún, listo para servir."),
        ("Galletas de pollo para perro", "Alimento", 19000, 33, "Premios crocantes para entrenamiento y consentir."),
        ("Ratón de peluche con catnip", "Juguetes", 9000, 45, "Relleno de hierba gatera para horas de juego."),
        ("Frisbee flexible para perro", "Juguetes", 17000, 28, "Suave con los dientes y fácil de lanzar."),
        ("Comedero doble antideslizante", "Accesorios", 26000, 19, "Acero inoxidable con base de caucho: agua y comida."),
        ("Transportadora mediana", "Accesorios", 120000, 6, "Ventilada y segura, para viajes y visitas al veterinario."),
        ("Arnés ajustable acolchado", "Accesorios", 45000, 17, "Reparte la fuerza del paseo y evita tirones al cuello."),
        ("Toallitas húmedas para mascotas x80", "Higiene", 18000, 40, "Limpian patas y pelaje sin necesidad de baño."),
        ("Multivitamínico para perros", "Salud", 52000, 21, "Refuerza defensas, pelaje y energía diaria."),
        ("Antipulgas en pipeta (3 unidades)", "Salud", 38000, 2, "Protección mensual contra pulgas y garrapatas."),
        ("Suplemento articular para perros", "Salud", 68000, 11, "Apoyo para articulaciones en perros adultos y senior."),
        ("Alimento completo para perro 400 gr", "Alimento", 14000, 30, "Porción pequeña de alimento balanceado, ideal para probar."),
        ("Carne para gato 100 gr", "Alimento", 6500, 50, "Alimento húmedo en trozos, sabor carne, para gatos exigentes."),
        ("Shampoo para gatos 250 ml", "Higiene", 29000, 16, "Fórmula suave que deja el pelaje brillante y sin enredos."),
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
        ("Consulta veterinaria general", "VETERINARIA", 70000, 30, "Revisión completa y orientación al propietario."),
        ("Vacunación y desparasitación", "VETERINARIA", 60000, 30, "Aplicación según el esquema recomendado por el médico."),
        ("Paseo de una hora", "PASEO", 25000, 60, "Paseo supervisado por zonas verdes cercanas."),
        ("Spa canino completo", "PELUQUERIA", 95000, 120, "Baño, corte, masaje, mascarilla hidratante y perfume."),
        ("Corte de uñas y limpieza de oídos", "PELUQUERIA", 30000, 30, "Cuidado rápido y sin estrés para el día a día."),
        ("Limpieza dental veterinaria", "VETERINARIA", 120000, 60, "Profilaxis dental con valoración del médico veterinario."),
        ("Control de peso y nutrición", "VETERINARIA", 45000, 30, "Plan de alimentación según edad, raza y actividad."),
        ("Paseo de media hora", "PASEO", 15000, 30, "Ideal para mascotas que necesitan una salida corta."),
    ]
    for nombre, tipo, precio, duracion, descripcion in servicios:
        Servicio.objects.get_or_create(
            nombre=nombre,
            defaults={"tipo": tipo, "precio": precio, "duracion_minutos": duracion, "descripcion": descripcion},
        )

    messages.success(request, "Datos de ejemplo cargados y roles creados correctamente.")
    return redirect("lista_productos")
