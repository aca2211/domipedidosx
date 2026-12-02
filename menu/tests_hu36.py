"""Tests HU36: promociones y combos con vigencia y cupo diario."""
from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from pedidos.tests import BaseTest
from .models import Promocion


class PromocionModeloTests(TestCase):
    def setUp(self):
        from menu.models import Sede, Category, Product
        self.sede = Sede.objects.create(name='Centro', address='Cra 1')
        cat = Category.objects.create(name='Comidas')
        self.burger = Product.objects.create(category=cat, name='Burger', description='d', price=Decimal('15000'))

    def promo(self, tipo='descuento', **extra):
        defaults = {'nombre': 'Black Friday', 'tipo': tipo,
                    'descuento_pct': Decimal('10') if tipo == 'descuento' else None,
                    'precio_fijo': Decimal('20000') if tipo == 'precio_fijo' else None}
        defaults.update(extra)
        return Promocion(**defaults)

    def test_promocion_descuento_valida(self):
        p = self.promo()
        p.full_clean()
        p.save()
        self.assertTrue(p.is_active)

    def test_promocion_precio_fijo_valida(self):
        p = self.promo(tipo='precio_fijo')
        p.full_clean()
        p.save()

    def test_descuento_sin_porcentaje_falla(self):
        with self.assertRaises(ValidationError) as ctx:
            self.promo(descuento_pct=None).full_clean()
        self.assertIn('descuento_pct', ctx.exception.message_dict)

    def test_precio_fijo_sin_monto_falla(self):
        with self.assertRaises(ValidationError) as ctx:
            self.promo(tipo='precio_fijo', precio_fijo=None).full_clean()
        self.assertIn('precio_fijo', ctx.exception.message_dict)

    def test_mezclar_descuento_y_precio_fijo_falla(self):
        with self.assertRaises(ValidationError):
            self.promo(precio_fijo=Decimal('10000')).full_clean()

    def test_vigente_hasta_antes_de_desde_falla(self):
        with self.assertRaises(ValidationError) as ctx:
            self.promo(vigente_desde=date(2026, 12, 31), vigente_hasta=date(2026, 1, 1)).full_clean()
        self.assertIn('vigente_hasta', ctx.exception.message_dict)

    def test_es_vigente_sin_fechas(self):
        p = self.promo(); p.save()
        self.assertTrue(p.es_vigente(date(2026, 11, 23)))

    def test_es_vigente_fuera_del_periodo(self):
        p = self.promo(vigente_desde=date(2026, 12, 1), vigente_hasta=date(2026, 12, 31)); p.save()
        self.assertFalse(p.es_vigente(date(2026, 11, 23)))

    def test_es_vigente_dentro_del_periodo(self):
        p = self.promo(vigente_desde=date(2026, 11, 1), vigente_hasta=date(2026, 11, 30)); p.save()
        self.assertTrue(p.es_vigente(date(2026, 11, 23)))

    def test_inactiva_no_es_vigente(self):
        p = self.promo(is_active=False); p.save()
        self.assertFalse(p.es_vigente())

    def test_calcular_total_con_descuento(self):
        p = self.promo(descuento_pct=Decimal('10')); p.save()
        self.assertEqual(p.calcular_total(Decimal('10000')), Decimal('9000'))

    def test_calcular_total_precio_fijo(self):
        p = self.promo(tipo='precio_fijo', precio_fijo=Decimal('25000')); p.save()
        self.assertEqual(p.calcular_total(Decimal('50000')), Decimal('25000'))

    def test_cupo_disponible_sin_limite(self):
        p = self.promo(); p.save()
        self.assertTrue(p.cupo_disponible())

    def test_cupo_disponible_con_limite(self):
        p = self.promo(cupo_diario=2); p.save()
        self.assertTrue(p.cupo_disponible())

    def test_aplica_a_sede_correcta(self):
        p = self.promo(); p.save()
        p.sedes.add(self.sede)
        self.assertTrue(p.aplica_a(self.sede, []))

    def test_no_aplica_a_otra_sede(self):
        from menu.models import Sede
        otra = Sede.objects.create(name='Norte', address='Av 3')
        p = self.promo(); p.save()
        p.sedes.add(self.sede)
        self.assertFalse(p.aplica_a(otra, []))

    def test_aplica_a_todas_las_sedes_si_no_tiene_restriccion(self):
        from menu.models import Sede
        otra = Sede.objects.create(name='Norte', address='Av 3')
        p = self.promo(); p.save()
        self.assertTrue(p.aplica_a(otra, []))

    def test_no_aplica_si_falta_producto_requerido(self):
        p = self.promo(); p.save()
        p.productos.add(self.burger)
        self.assertFalse(p.aplica_a(self.sede, []))

    def test_aplica_si_tiene_producto_requerido(self):
        p = self.promo(); p.save()
        p.productos.add(self.burger)
        self.assertTrue(p.aplica_a(self.sede, [self.burger.pk]))


class PromocionEnPedidoTests(BaseTest):
    """La promoción se aplica al confirmar el pedido (HU36)."""

    def promo_activa(self, **extra):
        defaults = {'nombre': 'Promo test', 'tipo': 'descuento', 'descuento_pct': Decimal('50')}
        defaults.update(extra)
        p = Promocion.objects.create(**defaults)
        return p

    def test_pedido_sin_promo_usa_precio_normal(self):
        self.agregar(self.burger)
        r = self.confirmar()
        from pedidos.models import Pedido
        pedido = Pedido.objects.get(cliente=self.cliente)
        self.assertIsNone(pedido.promocion)
        self.assertEqual(pedido.total, Decimal('15000'))

    def test_pedido_con_promo_descuento_aplica_el_precio(self):
        self.promo_activa()
        self.agregar(self.burger)
        self.confirmar()
        from pedidos.models import Pedido
        pedido = Pedido.objects.get(cliente=self.cliente)
        self.assertIsNotNone(pedido.promocion)
        self.assertEqual(pedido.total, Decimal('7500'))

    def test_promo_inactiva_no_aplica(self):
        self.promo_activa(is_active=False)
        self.agregar(self.burger)
        self.confirmar()
        from pedidos.models import Pedido
        pedido = Pedido.objects.get(cliente=self.cliente)
        self.assertIsNone(pedido.promocion)

    def test_promo_fuera_de_vigencia_no_aplica(self):
        self.promo_activa(vigente_desde=date(2025, 1, 1), vigente_hasta=date(2025, 12, 31))
        self.agregar(self.burger)
        self.confirmar()
        from pedidos.models import Pedido
        pedido = Pedido.objects.get(cliente=self.cliente)
        self.assertIsNone(pedido.promocion)

    def test_promo_precio_fijo_aplica(self):
        Promocion.objects.create(nombre='Combo', tipo='precio_fijo', precio_fijo=Decimal('5000'))
        self.agregar(self.burger)
        self.confirmar()
        from pedidos.models import Pedido
        pedido = Pedido.objects.get(cliente=self.cliente)
        self.assertIsNotNone(pedido.promocion)
        self.assertEqual(pedido.total, Decimal('5000'))
