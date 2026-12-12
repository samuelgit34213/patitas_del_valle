from django.shortcuts import render

from app_catalogo.models import Categoria, Producto, Servicio


def inicio(request):
    contexto = {
        "destacados": Producto.objects.filter(disponible=True, stock__gt=0).select_related("categoria")[:8],
        "servicios": Servicio.objects.filter(activo=True)[:6],
        "categorias": Categoria.objects.all(),
    }
    return render(request, "inicio.html", contexto)
