from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse

from menu.models import Category, Product, Promocion, Sede, SedeProduct, TopeCapacidad, ZonaCobertura
from users.models import Direccion

from .models import DetallePedido, Pedido

User = get_user_model()
URL = 'cargar_demo'


def cargar(**opciones):
    call_command(URL, stdout=StringIO(), **opciones)


def conteos():
    return {
        'sedes': Sede.objects.count(), 'categorias': Category.objects.count(),
        'productos': Product.objects.count(), 'sede_productos': SedeProduct.objects.count(),
        'usuarios': User.objects.count(), 'direcciones': Direccion.objects.count(),
        'pedidos': Pedido.objects.count(), 'detalles': DetallePedido.objects.count(),
    }


@override_settings(DEBUG=True)
class CargarDemoTests(TestCase):
    def test_catalogo_ampliado_tiene_fotos_y_categoria_sushi(self):
        cargar()
        sushi = Product.objects.filter(category__name='Sushi')
        self.assertSetEqual(set(sushi.values_list('name', flat=True)), {
            'Roll de Salmón', 'California Roll', 'Nigiri de Salmón',
            'Roll Tempura de Camarón',
        })
        self.assertFalse(Product.objects.filter(image='', image_url='').exists())
        Product.objects.filter(name='Arepa de Pollo').update(image_url='https://example.com/mi-foto.jpg')
        cargar()
        self.assertEqual(Product.objects.get(name='Arepa de Pollo').image_url, 'https://example.com/mi-foto.jpg')

    def test_crea_lo_que_pide_la_guia(self):
        cargar()
        c = conteos()
        self.assertEqual(c['sedes'], 4)
        self.assertEqual(c['categorias'], 9)
        self.assertEqual(c['productos'], 36)
        self.assertEqual(c['sede_productos'], 94)
        self.assertEqual(c['usuarios'], 10)
        self.assertEqual(c['direcciones'], 4)
        self.assertEqual(c['pedidos'], 16)
        self.assertEqual(ZonaCobertura.objects.count(), 4)
        self.assertEqual(TopeCapacidad.objects.count(), 1)
        self.assertEqual(Promocion.objects.count(), 3)
        self.assertEqual(
            set(User.objects.values_list('role', flat=True)), {'cliente', 'operador', 'cocina', 'repartidor', 'admin'},
        )

    def test_hay_disponibilidad_distinta_por_sede(self):
        cargar()
        self.assertFalse(SedeProduct.objects.get(
            sede__name='Sede Norte', product__name='Malteada de Chocolate',
        ).is_available)
        agotado = SedeProduct.objects.get(
            sede__name='Sede San Antonio', product__name='Helado de Vainilla',
        )
        self.assertEqual(agotado.stock, 0)
        self.assertFalse(agotado.is_available)
        self.assertFalse(SedeProduct.objects.filter(
            sede__name='Sede Centro', product__name='Arepa Mixta',
        ).exists())

    def test_se_puede_correr_dos_veces_sin_duplicar(self):
        cargar()
        primera = conteos()
        cargar()
        self.assertEqual(conteos(), primera)

    def test_amplia_una_demo_existente_sin_pisar_sus_cambios(self):
        with override_settings(DEBUG=False):
            cargar(force=True)
        anteriores = set(Pedido.objects.values_list('pk', flat=True))
        operador = User.objects.get(username='demo_operador')
        operador.sede = Sede.objects.get(name='Sede Norte')
        operador.save(update_fields=['sede'])
        Product.objects.filter(name='Gaseosa').update(price=5555)
        vinculo = SedeProduct.objects.get(sede__name='Sede Centro', product__name='Gaseosa')
        SedeProduct.objects.filter(pk=vinculo.pk).update(stock=7)

        cargar()
        self.assertTrue(anteriores.issubset(Pedido.objects.values_list('pk', flat=True)))
        self.assertEqual(Pedido.objects.count(), 16)
        self.assertEqual(Product.objects.get(name='Gaseosa').price, 5555)
        vinculo.refresh_from_db()
        self.assertEqual(vinculo.stock, 7)
        operador.refresh_from_db()
        self.assertEqual(operador.sede.name, 'Sede Norte')
        pedido = Pedido.objects.get(estado='en_camino')
        self.assertEqual(pedido.cliente.username, 'demo_cliente2')
        self.assertEqual(pedido.repartidor.username, 'demo_repartidor2')
        self.assertIsNotNone(pedido.repartidor_lat)
        self.assertFalse(Promocion.objects.get(nombre='Demo · Cupo diario').cupo_disponible())

    def test_ocultar_otros_esconde_productos_ajenos_sin_borrarlos(self):
        cat = Category.objects.create(name='Viejos')
        viejo = Product.objects.create(category=cat, name='Producto viejo', description='d', price=1000)
        sede = Sede.objects.create(name='Sede Centro', address='Cra 5 # 12-30, Centro')
        SedeProduct.objects.create(sede=sede, product=viejo)
        cargar(ocultar_otros=True)
        self.assertTrue(Product.objects.filter(pk=viejo.pk).exists())
        self.assertFalse(SedeProduct.objects.get(product=viejo).is_available)
        # los productos del demo siguen visibles
        self.assertEqual(SedeProduct.objects.filter(product__name='Gaseosa', is_available=True).count(), 4)

    def test_los_usuarios_entran_con_la_clave_demo(self):
        cargar()
        for rol in ('cliente', 'operador', 'cocina', 'repartidor', 'admin'):
            for sufijo in ('', '2'):
                username = f'demo_{rol}{sufijo}'
                self.assertTrue(self.client.login(username=username, password='demo1234'), username)

    def test_no_pisa_a_un_admin_real(self):
        real = User.objects.create_superuser('admin', password='clave-real-1', role='admin')
        cargar()
        real.refresh_from_db()
        self.assertTrue(real.check_password('clave-real-1'))

    def test_pedidos_en_todos_los_estados_con_totales_coherentes(self):
        cargar()
        estados = set(Pedido.objects.values_list('estado', flat=True))
        self.assertEqual(estados, {'recibido', 'en_preparacion', 'listo', 'en_camino', 'entregado', 'cancelado'})
        for pedido in Pedido.objects.prefetch_related('detalles'):
            self.assertEqual(pedido.subtotal, sum(d.subtotal for d in pedido.detalles.all()))
            base = pedido.subtotal
            if pedido.promocion:
                base = pedido.promocion.calcular_total(base)
            self.assertEqual(pedido.total, base + pedido.costo_domicilio)
            if pedido.tipo_entrega == 'domicilio':
                self.assertIsNotNone(pedido.direccion)

    def test_reiniciar_pedidos_recrea_los_del_cliente_demo(self):
        cargar()
        cliente = User.objects.get(username='demo_cliente')
        Pedido.objects.create(
            cliente=cliente, creado_por=cliente, sede=Sede.objects.first(),
            metodo_pago='efectivo', subtotal=1, total=1,
        )
        cargar(reiniciar_pedidos=True)
        self.assertEqual(Pedido.objects.count(), 16)

    def test_el_operador_entra_al_panel_y_al_admin_del_menu(self):
        cargar()
        self.client.login(username='demo_operador', password='demo1234')
        centro = Sede.objects.get(name='Sede Centro')
        panel = self.client.get(reverse('operador_panel') + f'?sede={centro.pk}')
        self.assertEqual(panel.status_code, 200)
        self.assertEqual(len(panel.context['pedidos']), 7)   # los de hoy en Sede Centro
        self.assertEqual(self.client.get('/admin/menu/').status_code, 200)

    def test_la_cocina_ve_pedidos_en_el_tablero(self):
        cargar()
        self.client.login(username='demo_cocina', password='demo1234')
        centro = Sede.objects.get(name='Sede Centro')
        columnas = self.client.get(reverse('cocina_tablero') + f'?sede={centro.pk}').context['columnas']
        self.assertEqual([len(c['pedidos']) for c in columnas], [2, 1, 2])

    def test_el_cliente_ve_sus_pedidos(self):
        cargar()
        self.client.login(username='demo_cliente', password='demo1234')
        r = self.client.get(reverse('mis_pedidos'))
        self.assertEqual(r.status_code, 200)


class CargarDemoSeguridadTests(TestCase):
    @override_settings(DEBUG=False)
    def test_no_corre_con_debug_apagado(self):
        with self.assertRaises(CommandError):
            cargar()
        self.assertEqual(User.objects.count(), 0)

    @override_settings(DEBUG=False)
    def test_force_lo_permite(self):
        cargar(force=True)
        self.assertEqual(Sede.objects.count(), 2)
