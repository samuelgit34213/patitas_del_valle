from django import template
from django.templatetags.static import static

register = template.Library()

IMAGENES_PRODUCTO = {
    "Concentrado adulto raza mediana 8 kg": "img/productos/concentrado-perro.jpg",
    "Concentrado gatito 3 kg": "img/productos/concentrado-gato.jpg",
    "Snacks dentales para perro": "img/productos/snacks-dentales.jpg",
    "Alimento húmedo salmón para gato (Pack × 6)": "img/productos/alimento-humedo-gato.jpg",
    "Galletas horneadas de avena y calabaza": "img/productos/galletas-avena.svg",
    "Pelota de caucho resistente": "img/productos/pelota-caucho.jpg",
    "Rascador de cartón para gato": "img/productos/rascador-gato.jpg",
    "Cuerda para morder": "img/productos/cuerda-dispensador.jpg",
    "Juguete interactivo dispensador de premios": "img/productos/juguete-dispensador.svg",
    "Varita con plumas y cascabel para gato": "img/productos/varita-plumas.svg",
    "Collar ajustable con placa": "img/productos/collar-placa.svg",
    "Correa retráctil 5 metros": "img/productos/correa-retractil.svg",
    "Cama acolchada mediana": "img/productos/cama-acolchada.svg",
    "Pechera ergonómica reflectiva": "img/productos/pechera-ergonomica.svg",
    "Comedero doble elevado en acero inoxidable": "img/productos/comedero-elevado.svg",
    "Shampoo hipoalergénico 500 ml": "img/productos/shampoo-hipoalergenico.svg",
    "Cepillo desenredante": "img/productos/cepillo-desenredante.svg",
    "Arena sanitaria 10 kg": "img/productos/arena-sanitaria.jpg",
    "Toallitas húmedas hipoalergénicas × 80": "img/productos/toallitas-humedas.svg",
    "Suplemento Omega 3 piel y pelaje": "img/productos/omega-3.svg",
    "Pipeta antipulgas y garrapatas": "img/productos/pipeta-antipulgas.svg",
    "Gel dental enzimático + dedal": "img/productos/gel-dental.svg",
}

IMAGENES_CATEGORIA = {
    "Alimento": "img/productos/concentrado-perro.jpg",
    "Juguetes": "img/productos/pelota-caucho.jpg",
    "Accesorios": "img/productos/collar-placa.svg",
    "Higiene": "img/productos/shampoo-hipoalergenico.svg",
    "Salud y Bienestar": "img/productos/omega-3.svg",
}

IMAGENES_SERVICIO = {
    "Baño y corte canino": "img/servicios/bano-corte-canino.svg",
    "Baño higiénico para gatos": "img/servicios/bano-gatos.svg",
    "Spa relajante con aromaterapia canina": "img/servicios/spa-aromaterapia.svg",
    "Corte de uñas, limpieza de oídos y glándulas": "img/servicios/corte-unas-oidos.svg",
    "Consulta veterinaria general": "img/servicios/consulta-veterinaria.svg",
    "Vacunación y desparasitación": "img/servicios/vacunacion-desparasitacion.svg",
    "Profilaxis dental y revisión oral": "img/servicios/profilaxis-dental.svg",
    "Paseo de una hora": "img/servicios/paseo-una-hora.svg",
    "Paseo ecológico grupal (2 horas)": "img/servicios/paseo-ecologico.svg",
}

IMAGENES_TIPO_SERVICIO = {
    "PELUQUERIA": "img/servicios/bano-corte-canino.svg",
    "VETERINARIA": "img/servicios/consulta-veterinaria.svg",
    "PASEO": "img/servicios/paseo-una-hora.svg",
}


@register.simple_tag
def imagen_producto(producto):
    """Devuelve la URL de la imagen subida del producto o su imagen estática asociada."""
    if getattr(producto, "imagen", None):
        try:
            return producto.imagen.url
        except ValueError:
            pass
    ruta = IMAGENES_PRODUCTO.get(producto.nombre)
    if not ruta and getattr(producto, "categoria", None):
        ruta = IMAGENES_CATEGORIA.get(producto.categoria.nombre)
    return static(ruta or "img/productos/concentrado-perro.jpg")


@register.simple_tag
def imagen_servicio(servicio):
    """Devuelve la URL de la imagen subida del servicio o su ilustración estática."""
    if getattr(servicio, "imagen", None):
        try:
            return servicio.imagen.url
        except ValueError:
            pass
    ruta = IMAGENES_SERVICIO.get(servicio.nombre) or IMAGENES_TIPO_SERVICIO.get(servicio.tipo)
    return static(ruta or "img/servicios/bano-corte-canino.svg")
