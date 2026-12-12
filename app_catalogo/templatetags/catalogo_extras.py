"""Filtro para elegir la ilustración de un producto o servicio sin foto subida."""
import unicodedata

from django import template

register = template.Library()

RUTA = "img/ilustraciones/"

# (palabra clave en el nombre, archivo). El orden importa: la primera coincidencia gana.
PRODUCTOS = [
    ("gatito", "concentrado-gato"),
    ("humeda", "lata"),
    ("concentrado", "concentrado-perro"),
    ("galletas", "snack"),
    ("snack", "snack"),
    ("pelota", "pelota"),
    ("raton", "raton"),
    ("frisbee", "frisbee"),
    ("rascador", "rascador"),
    ("cuerda", "cuerda"),
    ("collar", "collar"),
    ("correa", "correa"),
    ("arnes", "arnes"),
    ("comedero", "plato"),
    ("transportadora", "transportadora"),
    ("cama", "cama"),
    ("shampoo", "shampoo"),
    ("toallitas", "shampoo"),
    ("cepillo", "cepillo"),
    ("arena", "arena"),
    ("vitamin", "vitaminas"),
    ("suplemento", "vitaminas"),
    ("antipulgas", "antipulgas"),
]

SERVICIOS = [
    ("spa", "spa"),
    ("unas", "unas"),
    ("dental", "dental"),
    ("vacun", "vacuna"),
    ("gatos", "banio"),
]


def _normalizar(texto):
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")


@register.filter
def ilustracion(objeto):
    """Devuelve la ruta estática de la ilustración que corresponde al producto o servicio."""
    nombre = _normalizar(objeto.nombre)
    if hasattr(objeto, "tipo"):  # es un Servicio
        for clave, archivo in SERVICIOS:
            if clave in nombre:
                return f"{RUTA}{archivo}.jpg"
        return f"{RUTA}{objeto.tipo.lower()}.jpg"
    for clave, archivo in PRODUCTOS:
        if clave in nombre:
            return f"{RUTA}{archivo}.jpg"
    return f"{RUTA}huella.jpg"
