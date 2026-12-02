"""Tests HU35 (pantalla): acceso por rol, indicadores, filtros y accesos del menú."""
from datetime import time
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from menu.models import TopeCapacidad
from .models import Pedido
from .tests import BaseTest
from .tests_dashboard_datos import crear

User = get_user_model()


class DashboardVistaTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_user('admin1', password='x', role='admin')
        self.url = reverse('admin_dashboard')
        self.client.force_login(self.admin)

    def test_solo_el_administrador_entra(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.url).status_code, 302)          # anónimo -> login
        for usuario in (self.cliente, self.cocina):
            self.client.force_login(usuario)
            self.assertEqual(self.client.get(self.url).status_code, 403)
        operador = User.objects.create_user('ope', password='x', role='operador', sede=self.sede1)
        self.client.force_login(operador)
        self.assertEqual(self.client.get(self.url).status_code, 403)

    def test_muestra_los_indicadores_del_dia(self):
        hoy = timezone.localtime()
        crear(self.cliente, self.sede1, '20000', 'entregado', hoy)
        crear(self.cliente, self.sede1, '30000', 'recibido', hoy)
        crear(self.cliente, self.sede1, '5000', 'cancelado', hoy)
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context['indicadores']['pedidos'], 3)
        self.assertEqual(r.context['indicadores']['ventas'], Decimal('50000'))
        self.assertEqual(r.context['indicadores']['cancelaciones'], 1)
        self.assertContains(r, 'Pedidos de hoy')
        self.assertContains(r, 'Tiempo promedio de entrega')

    def test_filtra_por_sede(self):
        hoy = timezone.localtime()
        crear(self.cliente, self.sede1, '20000', 'entregado', hoy)
        crear(self.cliente, self.sede2, '70000', 'entregado', hoy)
        r = self.client.get(self.url, {'sede': self.sede2.pk})
        self.assertEqual(r.context['indicadores']['ventas'], Decimal('70000'))
        self.assertEqual(r.context['filtros']['sede'], self.sede2)
        self.assertEqual([o['sede'] for o in r.context['ocupacion']], ['Norte'])

    def test_periodo_valido_o_el_de_7_dias_por_defecto(self):
        self.assertEqual(self.client.get(self.url, {'dias': 30}).context['filtros']['dias'], 30)
        self.assertEqual(len(self.client.get(self.url, {'dias': 30}).context['graficas']['ventas_dias']['etiquetas']), 30)
        for malo in ('5', 'abc', ''):
            self.assertEqual(self.client.get(self.url, {'dias': malo}).context['filtros']['dias'], 7)

    def test_parametros_invalidos_no_rompen_la_pagina(self):
        self.assertEqual(self.client.get(self.url, {'sede': 'x', 'dias': '%'}).status_code, 200)
        self.assertEqual(self.client.get(self.url, {'sede': 9999}).status_code, 200)

    def test_incluye_los_datos_de_las_graficas_y_la_tabla_de_ocupacion(self):
        TopeCapacidad.objects.create(sede=self.sede1, hora_inicio=time(0, 0), hora_fin=time(23, 59), max_pedidos=10)
        crear(self.cliente, self.sede1, '20000', 'recibido', timezone.localtime())
        r = self.client.get(self.url)
        self.assertContains(r, 'id="datos-graficas"')
        self.assertContains(r, 'grafica-ocupacion')
        self.assertContains(r, 'tabla-ocupacion')
        self.assertEqual(r.context['graficas']['ocupacion']['etiquetas'], ['Centro'])
        self.assertEqual(r.context['graficas']['ocupacion']['porcentajes'], [10])

    def test_sin_topes_no_dibuja_la_grafica_de_ocupacion_pero_si_la_tabla(self):
        r = self.client.get(self.url)
        self.assertNotContains(r, 'id="grafica-ocupacion"')
        self.assertContains(r, 'Sin tope')

    def test_sin_pedidos_muestra_ceros_y_no_falla(self):
        r = self.client.get(self.url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context['indicadores']['pedidos'], 0)
        self.assertContains(r, '—')                                     # tiempo promedio sin datos

    def test_inicio_y_menu_del_administrador_enlazan_al_dashboard(self):
        r = self.client.get(reverse('home'))
        self.assertContains(r, self.url)

    def test_otros_roles_no_ven_el_enlace(self):
        self.client.force_login(self.cliente)
        self.assertNotContains(self.client.get(reverse('home')), self.url)
