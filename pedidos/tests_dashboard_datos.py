"""Tests HU35 (datos): indicadores, ventas por día, pedidos por hora y ocupación de la cocina."""
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from django.utils import timezone

from menu.models import Sede, TopeCapacidad
from .dashboard import (
    datos_dashboard, datos_graficas, indicadores_del_dia, ocupacion_por_sede,
    pedidos_por_hora, tiempo_promedio_entrega, ventas_por_dia,
)
from .models import HistorialEstado, Pedido
from .tests import BaseTest

HOY = date(2026, 11, 26)


def en(dia, hora=12, minuto=0):
    return timezone.make_aware(datetime.combine(dia, time(hora, minuto)))


def crear(cliente, sede, total='10000', estado='entregado', cuando=None, tipo='mostrador'):
    p = Pedido.objects.create(
        cliente=cliente, creado_por=cliente, sede=sede, tipo_entrega=tipo,
        metodo_pago='efectivo', subtotal=Decimal(total), total=Decimal(total), estado=estado,
    )
    if cuando:
        Pedido.objects.filter(pk=p.pk).update(created_at=cuando, updated_at=cuando)
        p.refresh_from_db()
    return p


class IndicadoresTests(BaseTest):
    def test_cuenta_pedidos_ventas_y_cancelaciones_del_dia(self):
        crear(self.cliente, self.sede1, '20000', 'entregado', en(HOY))
        crear(self.cliente, self.sede1, '30000', 'recibido', en(HOY, 13))
        crear(self.cliente, self.sede1, '99999', 'cancelado', en(HOY, 14))
        crear(self.cliente, self.sede1, '50000', 'entregado', en(HOY - timedelta(days=1)))   # ayer
        r = indicadores_del_dia(HOY)
        self.assertEqual(r['pedidos'], 3)
        self.assertEqual(r['ventas'], Decimal('50000'))       # los cancelados no suman
        self.assertEqual(r['cancelaciones'], 1)

    def test_dia_sin_pedidos(self):
        r = indicadores_del_dia(HOY)
        self.assertEqual((r['pedidos'], r['ventas'], r['cancelaciones']), (0, Decimal('0'), 0))
        self.assertIsNone(r['tiempo_promedio'])

    def test_filtra_por_sede(self):
        crear(self.cliente, self.sede1, '20000', cuando=en(HOY))
        crear(self.cliente, self.sede2, '70000', cuando=en(HOY))
        self.assertEqual(indicadores_del_dia(HOY, self.sede2)['ventas'], Decimal('70000'))
        self.assertEqual(indicadores_del_dia(HOY)['ventas'], Decimal('90000'))

    def test_tiempo_promedio_usa_el_historial_de_estados(self):
        p1 = crear(self.cliente, self.sede1, cuando=en(HOY, 12, 0))
        p2 = crear(self.cliente, self.sede1, cuando=en(HOY, 13, 0))
        HistorialEstado.objects.create(pedido=p1, estado='entregado', entrada=en(HOY, 12, 30))   # 30 min
        HistorialEstado.objects.create(pedido=p2, estado='entregado', entrada=en(HOY, 13, 50))   # 50 min
        self.assertEqual(tiempo_promedio_entrega(Pedido.objects.filter(estado='entregado')), 40)

    def test_tiempo_promedio_sin_historial_usa_la_ultima_actualizacion(self):
        p = crear(self.cliente, self.sede1, cuando=en(HOY, 12, 0))
        Pedido.objects.filter(pk=p.pk).update(updated_at=en(HOY, 12, 45))
        self.assertEqual(tiempo_promedio_entrega(Pedido.objects.filter(pk=p.pk)), 45)

    def test_el_tiempo_promedio_solo_cuenta_pedidos_entregados(self):
        p = crear(self.cliente, self.sede1, estado='entregado', cuando=en(HOY, 12, 0))
        HistorialEstado.objects.create(pedido=p, estado='entregado', entrada=en(HOY, 12, 20))
        crear(self.cliente, self.sede1, estado='en_camino', cuando=en(HOY, 12, 0))
        self.assertEqual(indicadores_del_dia(HOY)['tiempo_promedio'], 20)


class VentasPorDiaTests(BaseTest):
    def test_devuelve_un_registro_por_dia_con_ceros(self):
        crear(self.cliente, self.sede1, '10000', cuando=en(HOY))
        crear(self.cliente, self.sede1, '5000', cuando=en(HOY))
        crear(self.cliente, self.sede1, '8000', cuando=en(HOY - timedelta(days=2)))
        filas = ventas_por_dia(7, HOY)
        self.assertEqual(len(filas), 7)
        self.assertEqual(filas[-1]['fecha'], HOY)
        self.assertEqual(filas[0]['fecha'], HOY - timedelta(days=6))
        self.assertEqual((filas[-1]['pedidos'], filas[-1]['ventas']), (2, Decimal('15000')))
        self.assertEqual((filas[-3]['pedidos'], filas[-3]['ventas']), (1, Decimal('8000')))
        self.assertEqual((filas[-2]['pedidos'], filas[-2]['ventas']), (0, Decimal('0')))

    def test_etiqueta_dia_y_mes(self):
        self.assertEqual(ventas_por_dia(7, HOY)[-1]['etiqueta'], '26/11')

    def test_excluye_cancelados_y_pedidos_fuera_del_periodo(self):
        crear(self.cliente, self.sede1, '10000', 'cancelado', en(HOY))
        crear(self.cliente, self.sede1, '10000', 'entregado', en(HOY - timedelta(days=10)))
        self.assertEqual(sum(f['ventas'] for f in ventas_por_dia(7, HOY)), Decimal('0'))
        self.assertEqual(sum(f['ventas'] for f in ventas_por_dia(14, HOY)), Decimal('10000'))

    def test_filtra_por_sede(self):
        crear(self.cliente, self.sede1, '10000', cuando=en(HOY))
        crear(self.cliente, self.sede2, '3000', cuando=en(HOY))
        self.assertEqual(ventas_por_dia(7, HOY, self.sede2)[-1]['ventas'], Decimal('3000'))


class PedidosPorHoraTests(BaseTest):
    def test_cuenta_por_hora_local(self):
        crear(self.cliente, self.sede1, cuando=en(HOY, 12, 5))
        crear(self.cliente, self.sede1, cuando=en(HOY, 12, 55))
        crear(self.cliente, self.sede1, cuando=en(HOY, 19, 0))
        crear(self.cliente, self.sede1, estado='cancelado', cuando=en(HOY, 19, 30))
        crear(self.cliente, self.sede1, cuando=en(HOY - timedelta(days=1), 12))
        horas = pedidos_por_hora(HOY)
        self.assertEqual(len(horas), 24)
        self.assertEqual(horas[12]['pedidos'], 2)
        self.assertEqual(horas[19]['pedidos'], 1)
        self.assertEqual(horas[12]['etiqueta'], '12h')
        self.assertEqual(sum(h['pedidos'] for h in horas), 3)


class OcupacionTests(BaseTest):
    def setUp(self):
        super().setUp()
        self.momento = en(HOY, 12, 30)

    def tope(self, sede, maximo, inicio=time(12, 0), fin=time(15, 0)):
        return TopeCapacidad.objects.create(sede=sede, hora_inicio=inicio, hora_fin=fin, max_pedidos=maximo)

    def test_sede_sin_tope_solo_informa_pedidos_en_cocina(self):
        crear(self.cliente, self.sede1, estado='recibido', cuando=en(HOY, 12))
        crear(self.cliente, self.sede1, estado='en_preparacion', cuando=en(HOY, 12))
        crear(self.cliente, self.sede1, estado='listo', cuando=en(HOY, 12))
        fila = next(o for o in ocupacion_por_sede(self.momento) if o['sede'] == 'Centro')
        self.assertEqual(fila['en_cocina'], 2)
        self.assertEqual(fila['nivel'], 'sin_tope')
        self.assertIsNone(fila['porcentaje'])

    def test_porcentaje_y_niveles(self):
        self.tope(self.sede1, 10)
        self.tope(self.sede2, 4)
        for _ in range(2):
            crear(self.cliente, self.sede1, estado='recibido', cuando=en(HOY, 13))
        for _ in range(4):
            crear(self.cliente, self.sede2, estado='recibido', cuando=en(HOY, 13))
        filas = {o['sede']: o for o in ocupacion_por_sede(self.momento)}
        self.assertEqual((filas['Centro']['porcentaje'], filas['Centro']['nivel']), (20, 'normal'))
        self.assertEqual((filas['Norte']['porcentaje'], filas['Norte']['nivel']), (100, 'lleno'))
        self.assertEqual(filas['Centro']['franja'], '12:00–15:00')
        self.assertEqual(filas['Centro']['tope'], 10)

    def test_nivel_alerta_cerca_del_limite(self):
        self.tope(self.sede1, 10)                       # el umbral por defecto es 80 %
        for _ in range(8):
            crear(self.cliente, self.sede1, estado='recibido', cuando=en(HOY, 13))
        fila = next(o for o in ocupacion_por_sede(self.momento) if o['sede'] == 'Centro')
        self.assertEqual(fila['nivel'], 'alerta')

    def test_ignora_sedes_inactivas_y_puede_filtrar_una(self):
        Sede.objects.filter(pk=self.sede2.pk).update(is_active=False)
        self.assertEqual([o['sede'] for o in ocupacion_por_sede(self.momento)], ['Centro'])
        Sede.objects.filter(pk=self.sede2.pk).update(is_active=True)
        self.assertEqual([o['sede'] for o in ocupacion_por_sede(self.momento, self.sede2)], ['Norte'])


class DatosDashboardTests(BaseTest):
    def test_datos_y_graficas_tienen_la_forma_esperada(self):
        crear(self.cliente, self.sede1, '12000', cuando=en(HOY, 12))
        TopeCapacidad.objects.create(sede=self.sede1, hora_inicio=time(11, 0), hora_fin=time(15, 0), max_pedidos=5)
        datos = datos_dashboard(7, momento=en(HOY, 12, 30))
        self.assertEqual(datos['indicadores']['pedidos'], 1)
        g = datos_graficas(datos)
        self.assertEqual(len(g['ventas_dias']['etiquetas']), 7)
        self.assertEqual(g['ventas_dias']['ventas'][-1], 12000.0)
        self.assertEqual(len(g['por_hora']['pedidos']), 24)
        self.assertEqual(g['ocupacion']['etiquetas'], ['Centro'])      # solo sedes con tope
        self.assertEqual(g['ocupacion']['porcentajes'], [20])
