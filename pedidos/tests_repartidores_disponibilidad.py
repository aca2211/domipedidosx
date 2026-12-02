"""Tests HU42 (disponibilidad): estado de los repartidores y a quién sugerir."""
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from menu.models import Sede
from .models import Pedido
from .repartidores import estado_repartidores, repartidor_sugerido, repartidores_de_la_sede

User = get_user_model()


class BaseRepartidores(TestCase):
    def setUp(self):
        self.sede = Sede.objects.create(name='Centro', address='Cra 1')
        self.otra = Sede.objects.create(name='Norte', address='Av 3')
        self.cliente = User.objects.create_user('cli', password='x', role='cliente')
        self.ana = self.repartidor('ana', first_name='Ana')
        self.beto = self.repartidor('beto', first_name='Beto')

    def repartidor(self, username, sede='propia', **extra):
        sede = self.sede if sede == 'propia' else sede
        return User.objects.create_user(username, password='x', role='repartidor', sede=sede, **extra)

    def pedido(self, repartidor, estado, cuando=None):
        p = Pedido.objects.create(
            cliente=self.cliente, creado_por=self.cliente, sede=self.sede, repartidor=repartidor,
            metodo_pago='efectivo', subtotal=Decimal('10000'), total=Decimal('10000'), estado=estado,
        )
        if cuando:
            Pedido.objects.filter(pk=p.pk).update(updated_at=cuando)
        return p

    def estados(self):
        return {f['usuario'].username: f for f in estado_repartidores(self.sede)}


class ModeloTests(BaseRepartidores):
    def test_un_repartidor_nuevo_esta_disponible_por_defecto(self):
        self.assertTrue(self.ana.disponible)


class EstadoRepartidoresTests(BaseRepartidores):
    def test_disponible_por_defecto(self):
        f = self.estados()['ana']
        self.assertEqual((f['estado'], f['etiqueta']), ('disponible', 'Disponible'))
        self.assertEqual((f['en_entrega'], f['entregas_hoy']), (0, 0))

    def test_marcado_no_disponible(self):
        User.objects.filter(pk=self.ana.pk).update(disponible=False)
        self.assertEqual(self.estados()['ana']['estado'], 'no_disponible')

    def test_con_pedido_en_camino_esta_en_entrega(self):
        self.pedido(self.ana, 'en_camino')
        self.pedido(self.ana, 'en_camino')
        f = self.estados()['ana']
        self.assertEqual((f['estado'], f['en_entrega']), ('en_entrega', 2))

    def test_en_entrega_gana_sobre_no_disponible(self):
        self.pedido(self.ana, 'en_camino')
        User.objects.filter(pk=self.ana.pk).update(disponible=False)
        self.assertEqual(self.estados()['ana']['estado'], 'en_entrega')

    def test_al_entregar_vuelve_a_estar_disponible(self):
        p = self.pedido(self.ana, 'en_camino')
        Pedido.objects.filter(pk=p.pk).update(estado='entregado')
        self.assertEqual(self.estados()['ana']['estado'], 'disponible')

    def test_cuenta_solo_las_entregas_de_hoy(self):
        self.pedido(self.ana, 'entregado')
        self.pedido(self.ana, 'entregado')
        self.pedido(self.ana, 'entregado', cuando=timezone.now() - timedelta(days=2))
        self.pedido(self.beto, 'cancelado')
        f = self.estados()
        self.assertEqual(f['ana']['entregas_hoy'], 2)
        self.assertEqual(f['beto']['entregas_hoy'], 0)

    def test_incluye_repartidores_de_la_sede_y_sin_sede_pero_no_de_otras_sedes_ni_inactivos(self):
        self.repartidor('libre', sede=None)
        self.repartidor('lejano', sede=self.otra)
        baja = self.repartidor('baja')
        User.objects.filter(pk=baja.pk).update(is_active=False)
        User.objects.create_user('ope', password='x', role='operador', sede=self.sede)
        self.assertEqual(sorted(self.estados()), ['ana', 'beto', 'libre'])
        self.assertEqual(
            sorted(u.username for u in repartidores_de_la_sede(self.sede)), ['ana', 'beto', 'libre'],
        )

    def test_nombre_usa_el_nombre_completo_o_el_usuario(self):
        self.repartidor('sinnombre')
        f = self.estados()
        self.assertEqual(f['ana']['nombre'], 'Ana')
        self.assertEqual(f['sinnombre']['nombre'], 'sinnombre')


class RepartidorSugeridoTests(BaseRepartidores):
    def test_sin_repartidores_no_hay_sugerido(self):
        User.objects.filter(role='repartidor').delete()
        self.assertIsNone(repartidor_sugerido(self.sede))

    def test_sin_disponibles_no_hay_sugerido(self):
        User.objects.filter(role='repartidor').update(disponible=False)
        self.assertIsNone(repartidor_sugerido(self.sede))
        User.objects.filter(role='repartidor').update(disponible=True)
        self.pedido(self.ana, 'en_camino')
        self.pedido(self.beto, 'en_camino')
        self.assertIsNone(repartidor_sugerido(self.sede))

    def test_no_sugiere_a_quien_esta_en_entrega_ni_no_disponible(self):
        caro = self.repartidor('caro', first_name='Caro')
        self.pedido(self.ana, 'en_camino')
        User.objects.filter(pk=self.beto.pk).update(disponible=False)
        self.assertEqual(repartidor_sugerido(self.sede), caro)

    def test_sugiere_al_que_lleva_menos_entregas_hoy(self):
        self.pedido(self.ana, 'entregado')
        self.pedido(self.ana, 'entregado')
        self.pedido(self.beto, 'entregado')
        self.assertEqual(repartidor_sugerido(self.sede), self.beto)

    def test_con_empate_sugiere_al_que_lleva_mas_rato_libre(self):
        ahora = timezone.now()
        self.pedido(self.ana, 'entregado', cuando=ahora - timedelta(minutes=5))
        self.pedido(self.beto, 'entregado', cuando=ahora - timedelta(minutes=40))
        self.assertEqual(repartidor_sugerido(self.sede), self.beto)

    def test_con_todo_igual_gana_el_de_menor_id(self):
        self.assertEqual(repartidor_sugerido(self.sede), self.ana)

    def test_el_repartidor_sin_sede_tambien_puede_ser_sugerido(self):
        User.objects.filter(pk__in=[self.ana.pk, self.beto.pk]).update(disponible=False)
        libre = self.repartidor('libre', sede=None)
        self.assertEqual(repartidor_sugerido(self.sede), libre)
