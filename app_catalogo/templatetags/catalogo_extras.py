"""Filtro para elegir la imagen (carpeta static/img/productos/) de un producto o servicio.

Si no hay una imagen que corresponda, devuelve "" y la plantilla muestra un recuadro con emoji.
"""
import unicodedata

from django import template

register = template.Library()

RUTA = "img/productos/"

# (palabra clave en el nombre, archivo). Se compara sin tildes ni mayúsculas.
# El orden importa: la primera coincidencia gana.
PRODUCTOS = [
    ("alimento completo", "alimento completo para perro 400gr.jpg"),
    ("carne para gato", "carne para gato 100gr.jpg"),
    ("humeda", "carne para gato 100gr.jpg"),
    ("gatito", "alimento para gato 2kg.jpg"),
    ("cachorro", "alimento completo para perro 400gr.jpg"),
    ("concentrado", "alimento para perros adultos 8kg.jpg"),
    ("galletas", "snaks para gatos y perros.jpg"),
    ("snack", "snaks para gatos y perros.jpg"),
    ("pelota", "pelota grande con lazo.jpg"),
    ("rascador", "rascador para gatos.jpg"),
    ("cuerda", "cuerda para morder.jpg"),
    ("collar", "collar mascotas.jpg"),
    ("correa", "correa retractil.jpg"),
    ("cama", "cama.jpg"),
    ("shampoo para gatos", "shampoo para gatos.jpg"),
    ("shampoo", "shampoo para perros.jpg"),
    ("cepillo", "cepillo para perros y gatos.jpg"),
    ("arena", "arena sanitario.jpg"),
]

SERVICIOS = [
    ("vacun", "vacunacion para mascotas.jpg"),
    ("consulta", "consulta veterinaria.jpg"),
    ("control de peso", "consulta veterinaria.jpg"),
    ("bano", "baño para perros y gatos.jpg"),
    ("spa", "baño para perros y gatos.jpg"),
    ("paseo", "paseo de mascotas.jpg"),
]


def _normalizar(texto):
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")


@register.filter
def ilustracion(objeto):
    """Ruta estática de la imagen del producto o servicio, o "" si no hay una que corresponda."""
    nombre = _normalizar(objeto.nombre)
    lista = SERVICIOS if hasattr(objeto, "tipo") else PRODUCTOS
    for clave, archivo in lista:
        if clave in nombre:
            return f"{RUTA}{archivo}"
    return ""
