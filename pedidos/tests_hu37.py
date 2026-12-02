import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from menu.models import Sede
from users.models import Direccion
from .models import Pedido

User = get_user_model()


class MapaUbicacionRepartidorTests(TestCase):  # HU37
    def setUp(self):
        self.sede = Sede.objects.create(
            name='Sede Centro', address='Cra 1', opening_time='00:00', closing_time='23:59',
        )
        self.cliente = User.objects.create_user('cliente1', password='x', role='cliente')
        self.otro_cliente = User.objects.create_user('cliente2', password='x', role='cliente')
        self.repartidor = User.objects.create_user('rep1', password='x', role='repartidor')
        self.otro_repartidor = User.objects.create_user('rep2', password='x', role='repartidor')
        self.direccion = Direccion.objects.create(
            user=self.cliente, label='Casa', address='Calle 5 # 10-20',
        )
        self.pedido = Pedido.objects.create(
            cliente=self.cliente,
            creado_por=self.cliente,
            repartidor=self.repartidor,
            sede=self.sede,
            direccion=self.direccion,
            tipo_entrega='domicilio',
            metodo_pago='efectivo',
            subtotal=Decimal('25000'),
            costo_domicilio=Decimal('3000'),
            total=Decimal('28000'),
            estado='en_camino',
        )

    def test_repartidor_asignado_actualiza_ubicacion(self):
        self.client.force_login(self.repartidor)
        url = reverse('repartidor_ubicacion', args=[self.pedido.pk])
        resp = self.client.post(
            url,
            data=json.dumps({'lat': 3.174512, 'lng': -76.258901}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 200)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.repartidor_lat, Decimal('3.174512'))
        self.assertEqual(self.pedido.repartidor_lng, Decimal('-76.258901'))
        self.assertIsNotNone(self.pedido.ubicacion_actualizada_en)

    def test_otro_repartidor_no_puede_actualizar_ubicacion(self):
        self.client.force_login(self.otro_repartidor)
        url = reverse('repartidor_ubicacion', args=[self.pedido.pk])
        resp = self.client.post(
            url,
            data=json.dumps({'lat': 3.17, 'lng': -76.25}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 404)

    def test_rechaza_coordenadas_fuera_de_rango(self):
        self.client.force_login(self.repartidor)
        url = reverse('repartidor_ubicacion', args=[self.pedido.pk])
        resp = self.client.post(
            url,
            data=json.dumps({'lat': 120.5, 'lng': -76.25}),
            content_type='application/json',
        )
        self.assertEqual(resp.status_code, 400)

    def test_cliente_dueno_consulta_ubicacion_y_ve_mapa(self):
        self.pedido.repartidor_lat = Decimal('3.175000')
        self.pedido.repartidor_lng = Decimal('-76.259000')
        self.pedido.save()

        self.client.force_login(self.cliente)
        resp_json = self.client.get(reverse('pedido_ubicacion', args=[self.pedido.pk]))
        self.assertEqual(resp_json.status_code, 200)
        data = resp_json.json()
        self.assertTrue(data['tiene_ubicacion'])
        self.assertAlmostEqual(data['lat'], 3.175)

        resp_html = self.client.get(reverse('pedido_creado', args=[self.pedido.pk]))
        self.assertContains(resp_html, 'id="mapa-repartidor-cliente"')

    def test_cliente_ajeno_no_puede_consultar_ubicacion(self):
        self.client.force_login(self.otro_cliente)
        resp = self.client.get(reverse('pedido_ubicacion', args=[self.pedido.pk]))
        self.assertEqual(resp.status_code, 403)