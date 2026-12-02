"""Tests HU34: reportes de ventas por producto, categoría, sede, zona y período."""
from datetime import datetime
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from menu.models import Category, Product, ZonaCobertura
from users.models import Direccion
from .models import DetallePedido, Pedido
from .reportes_ventas import SIN_ZONA, reporte_ventas
from .tests import BaseTest

User = get_user_model()
DIA = timezone.make_aware(datetime(2026, 11, 20, 13, 0))
OTRO_DIA = timezone.make_aware(datetime(2026, 11, 25, 13, 0))


def _pedido(cliente, sede, momento=DIA, estado='entregado', tipo='domicilio', direccion=None):
    p = Pedido.objects.create(
        cliente=cliente, creado_por=cliente, sede=sede, tipo_entrega=tipo,
        direccion=direccion if tipo == 'domicilio' else None,
        metodo_pago='efectivo', subtotal=0, total=0, estado=estado,
    )
    Pedido.objects.filter(pk=p.pk).update(created_at=momento)
    return p


def _linea(pedido, producto, cantidad, precio):
    DetallePedido.objects.create(
        pedido=pedido, producto=producto, cantidad=cantidad,
        precio_unitario=Decimal(precio), subtotal=Decimal(precio) * cantidad,
    )


class ReporteVentasTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_user('admin1', password='x', role='admin')
        self.bebidas = Category.objects.create(name='Bebidas')
        self.soda.category = self.bebidas
        self.soda.save()
        # Ventas en sede1 (Centro) y sede2 (Norte), con un pedido cancelado que no debe contar
        p1 = _pedido(self.cliente, self.sede1, DIA)
        _linea(p1, self.burger, 2, '15000')
        _linea(p1, self.soda, 1, '4000')
        p2 = _pedido(self.otro, self.sede2, OTRO_DIA, tipo='mostrador')
        _linea(p2, self.burger, 1, '15000')
        p3 = _pedido(self.cliente, self.sede1, DIA, estado='cancelado')
        _linea(p3, self.papas, 5, '8000')

    def test_reporte_excluye_cancelados(self):
        r = reporte_ventas()
        self.assertEqual(r['totales']['ingresos'], Decimal('49000'))
        self.assertEqual(r['totales']['pedidos'], 2)
        self.assertNotIn('Papas', [p['nombre'] for p in r['por_producto']])

    def test_por_producto_ordenado_por_ingresos(self):
        r = reporte_ventas()
        nombres = [p['nombre'] for p in r['por_producto']]
        self.assertEqual(nombres, ['Burger', 'Soda'])
        self.assertEqual(r['por_producto'][0]['cantidad'], 3)
        self.assertEqual(r['por_producto'][0]['ingresos'], Decimal('45000'))

    def test_por_categoria(self):
        r = reporte_ventas()
        self.assertEqual(r['por_categoria'][0]['nombre'], 'Comidas')
        self.assertEqual(r['por_categoria'][0]['ingresos'], Decimal('45000'))
        self.assertEqual(r['por_categoria'][1]['nombre'], 'Bebidas')

    def test_por_sede(self):
        r = reporte_ventas()
        por_nombre = {s['nombre']: s for s in r['por_sede']}
        self.assertEqual(por_nombre['Centro']['pedidos'], 1)
        self.assertEqual(por_nombre['Centro']['ingresos'], Decimal('34000'))
        self.assertEqual(por_nombre['Norte']['ingresos'], Decimal('15000'))

    def test_filtro_por_sede(self):
        r = reporte_ventas(sede=self.sede2)
        self.assertEqual(r['totales']['ingresos'], Decimal('15000'))

    def test_filtro_por_categoria(self):
        r = reporte_ventas(categoria=self.bebidas)
        self.assertEqual(r['totales']['ingresos'], Decimal('4000'))

    def test_filtro_por_periodo(self):
        from datetime import date
        r = reporte_ventas(desde=date(2026, 11, 25), hasta=date(2026, 11, 25))
        self.assertEqual(r['totales']['ingresos'], Decimal('15000'))
        self.assertEqual(r['totales']['pedidos'], 1)

    def test_zona_domicilio_y_mostrador(self):
        zona = ZonaCobertura.objects.create(
            sede=self.sede1, nombre='Zona Granada', barrios='Granada', tarifa_domicilio=Decimal('3000'),
        )
        dir_granada = Direccion.objects.create(user=self.cliente, label='Casa', address='Calle Granada 10')
        p = _pedido(self.cliente, self.sede1, DIA, direccion=dir_granada)
        _linea(p, self.burger, 1, '15000')
        r = reporte_ventas()
        zonas = {z['nombre']: z for z in r['por_zona']}
        self.assertEqual(zonas['Zona Granada']['ingresos'], Decimal('15000'))
        self.assertEqual(zonas[SIN_ZONA]['pedidos'], 2)  # los dos pedidos de la setUp

    def test_filtro_por_zona(self):
        zona = ZonaCobertura.objects.create(
            sede=self.sede1, nombre='Zona Granada', barrios='Granada', tarifa_domicilio=Decimal('3000'),
        )
        dir_granada = Direccion.objects.create(user=self.cliente, label='Casa', address='Calle Granada 10')
        p = _pedido(self.cliente, self.sede1, DIA, direccion=dir_granada)
        _linea(p, self.burger, 1, '15000')
        r = reporte_ventas(zona=zona)
        self.assertEqual(r['totales']['ingresos'], Decimal('15000'))


class ReporteVentasVistaTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_user('admin1', password='x', role='admin')
        p = _pedido(self.cliente, self.sede1, DIA)
        _linea(p, self.burger, 2, '15000')
        self.url = reverse('admin_reportes_ventas')

    def test_cliente_no_puede_ver_el_reporte(self):
        self.client.force_login(self.cliente)
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_admin_ve_el_reporte(self):
        self.client.force_login(self.admin)
        res = self.client.get(self.url)
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Burger')
        self.assertContains(res, 'Por zona de cobertura')

    def test_fechas_invertidas_muestran_error(self):
        self.client.force_login(self.admin)
        res = self.client.get(self.url, {'desde': '2026-12-01', 'hasta': '2026-11-01'})
        self.assertContains(res, 'no puede ser posterior')
        self.assertIsNone(res.context['reporte'])

    def test_filtro_sede_por_url(self):
        self.client.force_login(self.admin)
        res = self.client.get(self.url, {'sede': self.sede2.id})
        self.assertEqual(res.context['reporte']['totales']['ingresos'], Decimal('0'))

    def test_parametros_invalidos_se_ignoran(self):
        self.client.force_login(self.admin)
        res = self.client.get(self.url, {'sede': 'abc', 'categoria': '99999', 'desde': 'no-fecha'})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.context['reporte']['totales']['ingresos'], Decimal('30000'))
