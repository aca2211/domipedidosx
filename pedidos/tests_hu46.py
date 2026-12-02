"""Tests HU46: alertas administrativas de capacidad y stock bajo en todas las sedes."""
from datetime import datetime, time
from decimal import Decimal
from unittest import mock

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from menu.models import SedeProduct, TopeCapacidad
from .models import Pedido
from .tests import BaseTest

User = get_user_model()
AHORA = timezone.make_aware(datetime(2026, 11, 23, 12, 30))


def _pedido_en(sede, cliente, momento=AHORA):
    p = Pedido.objects.create(
        cliente=cliente, creado_por=cliente, sede=sede,
        metodo_pago='efectivo', subtotal=1000, total=1000, estado='recibido',
    )
    Pedido.objects.filter(pk=p.pk).update(created_at=momento)
    return p


class AlertasAdminTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_user('super', password='x', role='admin')
        self.client.force_login(self.admin)
        self.url = reverse('admin_alertas')
        parche = mock.patch('pedidos.capacidad.timezone.localtime', return_value=AHORA)
        parche.start()
        self.addCleanup(parche.stop)

    # Acceso
    def test_cliente_no_puede_acceder(self):
        self.client.force_login(self.cliente)
        self.assertNotEqual(self.client.get(self.url).status_code, 200)

    def test_admin_puede_acceder(self):
        self.assertEqual(self.client.get(self.url).status_code, 200)

    # Capacidad
    def test_sin_topes_no_muestra_alerta_capacidad(self):
        r = self.client.get(self.url)
        self.assertContains(r, 'dentro del límite')
        self.assertNotContains(r, 'alert-danger')

    def test_sede_llena_muestra_alerta_roja(self):
        TopeCapacidad.objects.create(
            sede=self.sede1, hora_inicio=time(12, 0), hora_fin=time(14, 0), max_pedidos=1,
        )
        _pedido_en(self.sede1, self.otro)
        r = self.client.get(self.url)
        self.assertContains(r, 'alert-danger')
        self.assertContains(r, self.sede1.name)

    def test_sede_cerca_del_limite_muestra_alerta_amarilla(self):
        TopeCapacidad.objects.create(
            sede=self.sede1, hora_inicio=time(12, 0), hora_fin=time(14, 0),
            max_pedidos=5, umbral_alerta=80,
        )
        for _ in range(4):
            _pedido_en(self.sede1, self.otro)
        r = self.client.get(self.url)
        self.assertContains(r, 'alert-warning')

    def test_muestra_alertas_de_todas_las_sedes(self):
        for sede in [self.sede1, self.sede2]:
            TopeCapacidad.objects.create(
                sede=sede, hora_inicio=time(12, 0), hora_fin=time(14, 0), max_pedidos=1,
            )
            _pedido_en(sede, self.otro)
        r = self.client.get(self.url)
        self.assertContains(r, self.sede1.name)
        self.assertContains(r, self.sede2.name)

    # Stock
    def test_sin_stock_bajo_no_muestra_alerta_stock(self):
        r = self.client.get(self.url)
        self.assertContains(r, 'sobre el mínimo')

    def test_producto_bajo_minimo_aparece_en_la_tabla(self):
        SedeProduct.objects.filter(sede=self.sede1, product=self.burger).update(
            stock=2, stock_minimo=5,
        )
        r = self.client.get(self.url)
        self.assertContains(r, self.burger.name)
        self.assertContains(r, self.sede1.name)

    def test_producto_sobre_minimo_no_aparece(self):
        SedeProduct.objects.filter(sede=self.sede1, product=self.burger).update(
            stock=10, stock_minimo=5,
        )
        r = self.client.get(self.url)
        self.assertContains(r, 'sobre el mínimo')

    def test_producto_agotado_aparece_como_danger(self):
        SedeProduct.objects.filter(sede=self.sede1, product=self.burger).update(
            stock=0, stock_minimo=5,
        )
        r = self.client.get(self.url)
        self.assertContains(r, 'table-danger')
