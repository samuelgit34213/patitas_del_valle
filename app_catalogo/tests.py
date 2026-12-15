"""Codigo de catalogo de productos y servicios."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Categoria, Producto, Servicio
from .templatetags.catalogo_extras import ilustracion


class CatalogoTests(TestCase):
    def setUp(self):
        alimento = Categoria.objects.create(nombre="Alimento")
        juguetes = Categoria.objects.create(nombre="Juguetes")
        Producto.objects.create(nombre="Concentrado adulto", categoria=alimento, precio=100000, stock=10)
        Producto.objects.create(nombre="Pelota de caucho", categoria=juguetes, precio=15000, stock=5)
        Producto.objects.create(nombre="Producto oculto", categoria=juguetes, precio=9000, stock=5, disponible=False)

    def test_lista_muestra_solo_productos_disponibles(self):
        respuesta = self.client.get(reverse("lista_productos"))
        self.assertContains(respuesta, "Concentrado adulto")
        self.assertContains(respuesta, "Pelota de caucho")
        self.assertNotContains(respuesta, "Producto oculto")

    def test_filtro_por_categoria(self):
        categoria = Categoria.objects.get(nombre="Juguetes")
        respuesta = self.client.get(reverse("lista_productos"), {"categoria": categoria.id})
        self.assertContains(respuesta, "Pelota de caucho")
        self.assertNotContains(respuesta, "Concentrado adulto")

    def test_busqueda_por_nombre(self):
        respuesta = self.client.get(reverse("lista_productos"), {"q": "concentr"})
        self.assertContains(respuesta, "Concentrado adulto")
        self.assertNotContains(respuesta, "Pelota de caucho")

    def test_precio_se_muestra_con_separador_de_miles(self):
        respuesta = self.client.get(reverse("lista_productos"))
        self.assertContains(respuesta, "$100.000")

    def test_detalle_de_producto_existente(self):
        producto = Producto.objects.get(nombre="Concentrado adulto")
        respuesta = self.client.get(reverse("detalle_producto", args=[producto.id]))
        self.assertEqual(respuesta.status_code, 200)

    def test_detalle_de_producto_inexistente_da_404(self):
        self.assertEqual(self.client.get(reverse("detalle_producto", args=[9999])).status_code, 404)

    def test_detalle_de_producto_no_disponible_da_404(self):
        oculto = Producto.objects.get(nombre="Producto oculto")
        self.assertEqual(self.client.get(reverse("detalle_producto", args=[oculto.id])).status_code, 404)


class InicializarTests(TestCase):
    def test_cargar_datos_dos_veces_no_duplica(self):
        administrador = User.objects.create_superuser("root", "root@correo.example", "ClaveSegura#2026")
        self.client.force_login(administrador)

        self.client.get(reverse("inicializar"))
        self.client.get(reverse("inicializar"))

        self.assertEqual(Categoria.objects.count(), 5)
        self.assertEqual(Producto.objects.count(), 27)
        self.assertEqual(Servicio.objects.count(), 10)

    def test_visitante_anonimo_es_enviado_al_login(self):
        respuesta = self.client.get(reverse("inicializar"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)


class IlustracionTests(TestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre="Alimento")

    def producto(self, nombre):
        return Producto(nombre=nombre, categoria=self.categoria, precio=1, stock=1)

    def test_producto_usa_la_imagen_que_le_corresponde(self):
        self.assertEqual(ilustracion(self.producto("Concentrado gatito 3 kg")), "img/productos/alimento para gato 2kg.jpg")
        self.assertEqual(
            ilustracion(self.producto("Concentrado adulto raza mediana 8 kg")),
            "img/productos/alimento para perros adultos 8kg.jpg",
        )
        self.assertEqual(ilustracion(self.producto("Shampoo para gatos 250 ml")), "img/productos/shampoo para gatos.jpg")
        self.assertEqual(ilustracion(self.producto("Shampoo hipoalergénico 500 ml")), "img/productos/shampoo para perros.jpg")

    def test_producto_sin_imagen_devuelve_vacio(self):
        self.assertEqual(ilustracion(self.producto("Algo nuevo")), "")

    def test_servicio_usa_su_imagen_o_ninguna(self):
        paseo = Servicio(nombre="Paseo de una hora", tipo="PASEO", precio=1)
        bano = Servicio(nombre="Baño higiénico para gatos", tipo="PELUQUERIA", precio=1)
        unas = Servicio(nombre="Corte de uñas y limpieza de oídos", tipo="PELUQUERIA", precio=1)
        self.assertEqual(ilustracion(paseo), "img/productos/paseo de mascotas.jpg")
        self.assertEqual(ilustracion(bano), "img/productos/bano para perros y gatos.jpg")
        self.assertEqual(ilustracion(unas), "")

    def test_todas_las_imagenes_referenciadas_existen(self):
        from pathlib import Path

        from django.conf import settings

        from .templatetags.catalogo_extras import PRODUCTOS, RUTA, SERVICIOS

        for _, archivo in PRODUCTOS + SERVICIOS:
            self.assertTrue((Path(settings.BASE_DIR) / "static" / RUTA / archivo).exists(), archivo)


class AdminValoresTests(TestCase):
    """El panel de administración no debe aceptar precios ni cantidades vacíos o negativos."""

    def setUp(self):
        self.admin = User.objects.create_superuser("root", "root@correo.example", "ClaveSegura#2026")
        self.client.force_login(self.admin)
        self.categoria = Categoria.objects.create(nombre="Alimento")
        self.url_producto = "/admin/app_catalogo/producto/add/"
        self.url_servicio = "/admin/app_catalogo/servicio/add/"

    def datos_producto(self, **cambios):
        datos = {
            "nombre": "Producto de prueba",
            "descripcion": "",
            "precio": "10000",
            "stock": "5",
            "categoria": self.categoria.id,
            "disponible": "on",
        }
        datos.update(cambios)
        return datos

    def datos_servicio(self, **cambios):
        datos = {
            "nombre": "Servicio de prueba",
            "tipo": "PASEO",
            "descripcion": "",
            "precio": "20000",
            "duracion_minutos": "60",
            "activo": "on",
        }
        datos.update(cambios)
        return datos

    # --- productos: formulario de creación ---
    def test_producto_valido_se_guarda(self):
        self.client.post(self.url_producto, self.datos_producto())
        self.assertEqual(Producto.objects.filter(nombre="Producto de prueba").count(), 1)

    def test_producto_con_precio_negativo_es_rechazado(self):
        respuesta = self.client.post(self.url_producto, self.datos_producto(precio="-5000"))
        self.assertContains(respuesta, "El precio debe ser mayor que cero.")
        self.assertEqual(Producto.objects.count(), 0)

    def test_producto_con_precio_cero_es_rechazado(self):
        respuesta = self.client.post(self.url_producto, self.datos_producto(precio="0"))
        self.assertContains(respuesta, "El precio debe ser mayor que cero.")
        self.assertEqual(Producto.objects.count(), 0)

    def test_producto_con_precio_vacio_es_rechazado(self):
        respuesta = self.client.post(self.url_producto, self.datos_producto(precio=""))
        self.assertContains(respuesta, "Este campo es obligatorio.")
        self.assertEqual(Producto.objects.count(), 0)

    def test_producto_con_cantidad_negativa_es_rechazado(self):
        respuesta = self.client.post(self.url_producto, self.datos_producto(stock="-3"))
        self.assertContains(respuesta, "mayor o igual a 0")
        self.assertEqual(Producto.objects.count(), 0)

    def test_producto_con_cantidad_vacia_es_rechazado(self):
        respuesta = self.client.post(self.url_producto, self.datos_producto(stock=""))
        self.assertContains(respuesta, "Este campo es obligatorio.")
        self.assertEqual(Producto.objects.count(), 0)

    def test_producto_con_cantidad_cero_es_valido(self):
        # Cero unidades = producto agotado, que el sistema ya maneja.
        self.client.post(self.url_producto, self.datos_producto(stock="0"))
        self.assertEqual(Producto.objects.get().stock, 0)

    # --- productos: edición rápida en la lista (list_editable) ---
    def editar_en_lista(self, producto, **campos):
        datos = {
            "form-TOTAL_FORMS": "1",
            "form-INITIAL_FORMS": "1",
            "form-MIN_NUM_FORMS": "0",
            "form-MAX_NUM_FORMS": "1000",
            "form-0-id": producto.id,
            "form-0-precio": str(producto.precio),
            "form-0-stock": str(producto.stock),
            "form-0-disponible": "on",
            "_save": "Guardar",
        }
        for nombre, valor in campos.items():
            datos[f"form-0-{nombre}"] = valor
        return self.client.post("/admin/app_catalogo/producto/", datos)

    def test_edicion_rapida_rechaza_precio_negativo(self):
        producto = Producto.objects.create(nombre="Algo", categoria=self.categoria, precio=10000, stock=5)
        respuesta = self.editar_en_lista(producto, precio="-1")
        self.assertContains(respuesta, "El precio debe ser mayor que cero.")
        producto.refresh_from_db()
        self.assertEqual(producto.precio, 10000)

    def test_edicion_rapida_rechaza_cantidad_negativa_o_vacia(self):
        producto = Producto.objects.create(nombre="Algo", categoria=self.categoria, precio=10000, stock=5)
        self.editar_en_lista(producto, stock="-2")
        self.editar_en_lista(producto, stock="")
        producto.refresh_from_db()
        self.assertEqual(producto.stock, 5)

    def test_edicion_rapida_acepta_valores_validos(self):
        producto = Producto.objects.create(nombre="Algo", categoria=self.categoria, precio=10000, stock=5)
        self.editar_en_lista(producto, precio="12500", stock="9")
        producto.refresh_from_db()
        self.assertEqual((producto.precio, producto.stock), (12500, 9))

    # --- servicios ---
    def test_servicio_valido_se_guarda(self):
        self.client.post(self.url_servicio, self.datos_servicio())
        self.assertEqual(Servicio.objects.filter(nombre="Servicio de prueba").count(), 1)

    def test_servicio_con_precio_negativo_o_vacio_es_rechazado(self):
        r1 = self.client.post(self.url_servicio, self.datos_servicio(precio="-1"))
        r2 = self.client.post(self.url_servicio, self.datos_servicio(precio=""))
        self.assertContains(r1, "El precio debe ser mayor que cero.")
        self.assertContains(r2, "Este campo es obligatorio.")
        self.assertEqual(Servicio.objects.count(), 0)

    def test_servicio_con_duracion_cero_negativa_o_vacia_es_rechazado(self):
        for valor in ("0", "-30", ""):
            self.client.post(self.url_servicio, self.datos_servicio(duracion_minutos=valor))
        self.assertEqual(Servicio.objects.count(), 0)

    def test_los_campos_del_panel_traen_limites_html(self):
        respuesta = self.client.get(self.url_producto)
        self.assertContains(respuesta, 'min="0.01"')
        self.assertContains(respuesta, 'min="0"')


class LogoTests(TestCase):
    def test_la_portada_muestra_el_logo_en_el_titulo(self):
        from pathlib import Path

        from django.conf import settings

        self.assertTrue((Path(settings.BASE_DIR) / "static" / "img" / "logo.png").exists())
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, 'class="logo-marca"')
        self.assertContains(respuesta, "img/logo.png")
        self.assertNotContains(respuesta, "🐾 Patitas del Valle")
