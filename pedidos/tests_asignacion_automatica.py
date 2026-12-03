"""Tests HU42 (asignación): asignar automáticamente, marcar disponibilidad y panel del operador."""
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from menu.models import Sede
from .models import Pedido

User = get_user_model()


class BaseAsignacion(TestCase):
    def setUp(self):
        self.sede = Sede.objects.create(name='Centro', address='Cra 1')
        self.otra = Sede.objects.create(name='Norte', address='Av 3')
        self.operador = User.objects.create_user('ope', password='x', role='operador', sede=self.sede)
        self.cliente = User.objects.create_user('cli', password='x', role='cliente')
        self.ana = User.objects.create_user('ana', password='x', role='repartidor', sede=self.sede, first_name='Ana')
        self.beto = User.objects.create_user('beto', password='x', role='repartidor', sede=self.sede, first_name='Beto')
        self.client.force_login(self.operador)

    def pedido(self, estado='listo', tipo='domicilio', sede=None, repartidor=None, cuando=None):
        p = Pedido.objects.create(
            cliente=self.cliente, creado_por=self.cliente, sede=sede or self.sede, tipo_entrega=tipo,
            repartidor=repartidor, metodo_pago='efectivo',
            subtotal=Decimal('25000'), total=Decimal('25000'), estado=estado,
        )
        if cuando:
            Pedido.objects.filter(pk=p.pk).update(updated_at=cuando)
        return p

    def auto(self, pedido):
        return self.client.post(reverse('operador_asignar_repartidor_auto', args=[pedido.pk]))

    def mensajes(self, respuesta):
        return [str(m) for m in get_messages(respuesta.wsgi_request)]


class AsignarAutomaticoTests(BaseAsignacion):
    def test_asigna_al_repartidor_sugerido_y_pasa_a_en_camino(self):
        p = self.pedido()
        r = self.auto(p)
        self.assertRedirects(r, reverse('operador_panel'))
        p.refresh_from_db()
        self.assertEqual(p.repartidor, self.ana)               # empatan: el de menor id
        self.assertEqual(p.estado, 'en_camino')
        self.assertIn('asignado automáticamente a Ana', ' '.join(self.mensajes(r)))

    def test_elige_al_que_lleva_menos_entregas_hoy(self):
        self.pedido('entregado', repartidor=self.ana)
        p = self.pedido()
        self.auto(p)
        p.refresh_from_db()
        self.assertEqual(p.repartidor, self.beto)

    def test_salta_a_quien_esta_en_entrega_o_no_disponible(self):
        self.pedido('en_camino', repartidor=self.ana)
        User.objects.filter(pk=self.beto.pk).update(disponible=False)
        caro = User.objects.create_user('caro', password='x', role='repartidor', sede=self.sede)
        p = self.pedido()
        self.auto(p)
        p.refresh_from_db()
        self.assertEqual(p.repartidor, caro)

    def test_dos_pedidos_seguidos_reparten_entre_dos_repartidores(self):
        p1, p2 = self.pedido(), self.pedido()
        self.auto(p1)
        self.auto(p2)
        p1.refresh_from_db(); p2.refresh_from_db()
        self.assertEqual({p1.repartidor, p2.repartidor}, {self.ana, self.beto})

    def test_sin_disponibles_avisa_y_no_cambia_el_pedido(self):
        User.objects.filter(role='repartidor').update(disponible=False)
        p = self.pedido()
        r = self.auto(p)
        p.refresh_from_db()
        self.assertEqual((p.estado, p.repartidor), ('listo', None))
        self.assertIn('No hay repartidores disponibles', ' '.join(self.mensajes(r)))

    def test_solo_pedidos_listos_a_domicilio(self):
        for estado, tipo in (('en_preparacion', 'domicilio'), ('listo', 'mostrador')):
            p = self.pedido(estado, tipo)
            self.auto(p)
            p.refresh_from_db()
            self.assertIsNone(p.repartidor)
            self.assertEqual(p.estado, estado)

    def test_un_pedido_de_otra_sede_da_404(self):
        p = self.pedido(sede=self.otra)
        self.assertEqual(self.auto(p).status_code, 404)

    def test_solo_el_operador_y_solo_por_post(self):
        p = self.pedido()
        self.assertEqual(self.client.get(reverse('operador_asignar_repartidor_auto', args=[p.pk])).status_code, 405)
        self.client.force_login(self.cliente)
        self.assertEqual(self.auto(p).status_code, 403)
        self.client.logout()
        self.assertEqual(self.auto(p).status_code, 302)


class DisponibilidadTests(BaseAsignacion):
    def url(self, repartidor):
        return reverse('operador_repartidor_disponibilidad', args=[repartidor.pk])

    def test_marcar_no_disponible_y_de_nuevo_disponible(self):
        r = self.client.post(self.url(self.ana), {'disponible': '0'})
        self.assertRedirects(r, reverse('operador_panel'))
        self.ana.refresh_from_db()
        self.assertFalse(self.ana.disponible)
        self.assertIn('Ana quedó marcado como no disponible', ' '.join(self.mensajes(r)))
        self.client.post(self.url(self.ana), {'disponible': '1'})
        self.ana.refresh_from_db()
        self.assertTrue(self.ana.disponible)

    def test_un_valor_raro_lo_deja_no_disponible(self):
        self.client.post(self.url(self.ana), {'disponible': 'si'})
        self.ana.refresh_from_db()
        self.assertFalse(self.ana.disponible)

    def test_no_se_puede_tocar_un_repartidor_de_otra_sede(self):
        lejano = User.objects.create_user('lej', password='x', role='repartidor', sede=self.otra)
        self.assertEqual(self.client.post(self.url(lejano), {'disponible': '0'}).status_code, 404)
        lejano.refresh_from_db()
        self.assertTrue(lejano.disponible)

    def test_solo_aplica_a_repartidores(self):
        self.assertEqual(self.client.post(self.url(self.cliente), {'disponible': '0'}).status_code, 404)

    def test_solo_el_operador_y_solo_por_post(self):
        self.assertEqual(self.client.get(self.url(self.ana)).status_code, 405)
        self.client.force_login(self.cliente)
        self.assertEqual(self.client.post(self.url(self.ana), {'disponible': '0'}).status_code, 403)
        self.client.force_login(self.ana)
        self.assertEqual(self.client.post(self.url(self.ana), {'disponible': '0'}).status_code, 403)

    def test_la_asignacion_manual_rechaza_a_un_no_disponible(self):
        User.objects.filter(pk=self.ana.pk).update(disponible=False)
        p = self.pedido()
        r = self.client.post(reverse('operador_asignar_repartidor', args=[p.pk]), {'repartidor_id': self.ana.pk})
        p.refresh_from_db()
        self.assertEqual((p.estado, p.repartidor), ('listo', None))
        self.assertIn('no disponible', ' '.join(self.mensajes(r)))

    def test_rechaza_otro_pedido_hasta_que_el_repartidor_entregue(self):
        en_camino = self.pedido('en_camino', repartidor=self.ana)
        nuevo = self.pedido()
        url = reverse('operador_asignar_repartidor', args=[nuevo.pk])

        respuesta = self.client.post(url, {'repartidor_id': self.ana.pk})
        self.assertIn('ya tiene un pedido en camino', ' '.join(self.mensajes(respuesta)))
        nuevo.refresh_from_db()
        self.assertEqual((nuevo.estado, nuevo.repartidor_id), ('listo', None))

        self.client.force_login(self.ana)
        self.client.post(reverse('repartidor_entregar', args=[en_camino.pk]))
        en_camino.refresh_from_db()
        self.assertEqual(en_camino.estado, 'entregado')

        self.client.force_login(self.operador)
        self.client.post(url, {'repartidor_id': self.ana.pk})
        nuevo.refresh_from_db()
        self.assertEqual((nuevo.estado, nuevo.repartidor_id), ('en_camino', self.ana.pk))


class PanelOperadorRepartidoresTests(BaseAsignacion):
    def test_el_panel_lista_repartidores_con_su_estado_y_el_sugerido(self):
        self.pedido('en_camino', repartidor=self.ana)
        User.objects.filter(pk=self.beto.pk).update(disponible=False)
        caro = User.objects.create_user('caro', password='x', role='repartidor', sede=self.sede)
        r = self.client.get(reverse('operador_panel'))
        estados = {f['usuario'].username: f['estado'] for f in r.context['repartidores']}
        self.assertEqual(estados, {'ana': 'en_entrega', 'beto': 'no_disponible', 'caro': 'disponible'})
        self.assertEqual(r.context['repartidor_sugerido'], caro)
        self.assertContains(r, 'panel-repartidores')
        self.assertContains(r, 'En entrega (1)')
        self.assertContains(r, 'Sugerido')

    def test_sin_repartidores_no_muestra_la_tarjeta(self):
        User.objects.filter(role='repartidor').delete()
        r = self.client.get(reverse('operador_panel'))
        self.assertNotContains(r, 'panel-repartidores')
        self.assertIsNone(r.context['repartidor_sugerido'])

    def test_el_selector_trae_al_sugerido_marcado_y_desactiva_a_los_no_disponibles(self):
        User.objects.filter(pk=self.ana.pk).update(disponible=False)
        p = self.pedido()
        r = self.client.get(reverse('operador_panel'))
        html = r.content.decode()
        self.assertIn(f'<option value="{self.beto.pk}" selected>Beto · Disponible</option>', html)
        self.assertIn(f'<option value="{self.ana.pk}" disabled>Ana · No disponible</option>', html)
        self.assertContains(r, reverse('operador_asignar_repartidor_auto', args=[p.pk]))

    def test_no_hay_selector_si_el_pedido_no_esta_listo(self):
        self.pedido('en_preparacion')
        r = self.client.get(reverse('operador_panel'))
        self.assertNotContains(r, 'Elegir repartidor')

    def test_un_repartidor_sin_sede_aparece_en_el_panel(self):
        User.objects.create_user('libre', password='x', role='repartidor', sede=None)
        r = self.client.get(reverse('operador_panel'))
        self.assertIn('libre', [f['usuario'].username for f in r.context['repartidores']])
