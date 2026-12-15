"""Codigo de catalogo de productos y servicios."""

from django.contrib import admin
from django.utils.html import format_html

from .models import Categoria, Producto, Servicio


class ValoresPositivosMixin:
    """Ayuda en el navegador: los campos numéricos no aceptan vacíos ni negativos.

    La validación de verdad está en los modelos (validators) y también se aplica en el servidor.
    """

    limites = {}  # nombre del campo -> atributos HTML

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        campo = super().formfield_for_dbfield(db_field, request, **kwargs)
        if campo is not None and db_field.name in self.limites:
            campo.widget.attrs.update(self.limites[db_field.name])
            campo.required = True
        return campo


class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "descripcion")
    search_fields = ("nombre",)


class ProductoAdmin(ValoresPositivosMixin, admin.ModelAdmin):
    limites = {
        "precio": {"min": "0.01", "step": "0.01", "required": True},
        "stock": {"min": "0", "step": "1", "required": True},
    }
    list_display = ("nombre", "categoria", "precio", "stock", "alerta_stock", "disponible")
    list_filter = ("categoria", "disponible")
    search_fields = ("nombre", "categoria__nombre")
    list_editable = ("precio", "stock", "disponible")
    ordering = ("nombre",)

    @admin.display(description="Estado del inventario", ordering="stock")
    def alerta_stock(self, obj):
        if obj.stock == 0:
            return format_html('<span style="color: #b02a37; font-weight: bold;">{}</span>', "Agotado")
        if obj.stock < 5:
            return format_html('<span style="color: #b45309; font-weight: bold;">¡Bajo stock! ({})</span>', obj.stock)
        return "Suficiente"


class ServicioAdmin(ValoresPositivosMixin, admin.ModelAdmin):
    limites = {
        "precio": {"min": "0.01", "step": "0.01", "required": True},
        "duracion_minutos": {"min": "1", "step": "1", "required": True},
    }
    list_display = ("nombre", "tipo", "precio", "duracion_minutos", "activo")
    list_filter = ("tipo", "activo")
    search_fields = ("nombre",)
    list_editable = ("precio", "activo")


admin.site.register(Categoria, CategoriaAdmin)
admin.site.register(Producto, ProductoAdmin)
admin.site.register(Servicio, ServicioAdmin)
