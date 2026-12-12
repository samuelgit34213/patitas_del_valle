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
        self.assertEqual(Producto.objects.count(), 24)
        self.assertEqual(Servicio.objects.count(), 10)

    def test_visitante_anonimo_es_enviado_al_login(self):
        respuesta = self.client.get(reverse("inicializar"))
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("login"), respuesta.url)


class IlustracionTests(TestCase):
    def test_producto_usa_su_ilustracion_por_nombre(self):
        categoria = Categoria.objects.create(nombre="Alimento")
        gatito = Producto(nombre="Concentrado gatito 3 kg", categoria=categoria, precio=1, stock=1)
        perro = Producto(nombre="Concentrado adulto 8 kg", categoria=categoria, precio=1, stock=1)
        self.assertTrue(ilustracion(gatito).endswith("concentrado-gato.jpg"))
        self.assertTrue(ilustracion(perro).endswith("concentrado-perro.jpg"))

    def test_producto_desconocido_usa_la_huella(self):
        categoria = Categoria.objects.create(nombre="Otros")
        raro = Producto(nombre="Algo nuevo", categoria=categoria, precio=1, stock=1)
        self.assertTrue(ilustracion(raro).endswith("huella.jpg"))

    def test_servicio_usa_ilustracion_por_palabra_o_por_tipo(self):
        spa = Servicio(nombre="Spa canino completo", tipo="PELUQUERIA", precio=1)
        paseo = Servicio(nombre="Paseo de una hora", tipo="PASEO", precio=1)
        self.assertTrue(ilustracion(spa).endswith("spa.jpg"))
        self.assertTrue(ilustracion(paseo).endswith("paseo.jpg"))
