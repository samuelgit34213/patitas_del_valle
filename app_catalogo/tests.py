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
        self.assertEqual(ilustracion(bano), "img/productos/baño para perros y gatos.jpg")
        self.assertEqual(ilustracion(unas), "")

    def test_todas_las_imagenes_referenciadas_existen(self):
        from pathlib import Path

        from django.conf import settings

        from .templatetags.catalogo_extras import PRODUCTOS, RUTA, SERVICIOS

        for _, archivo in PRODUCTOS + SERVICIOS:
            self.assertTrue((Path(settings.BASE_DIR) / "static" / RUTA / archivo).exists(), archivo)
