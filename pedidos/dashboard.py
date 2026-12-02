"""Datos del dashboard del administrador (HU35).

Indicadores del día, ventas de los últimos días, pedidos por hora y ocupación de la cocina
por sede. Los pedidos cancelados no cuentan como venta. «Ventas» es el total cobrado al
cliente (incluye domicilio y descuentos), a diferencia de los reportes de HU34, que
desglosan solo lo vendido por producto.
"""
from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from menu.models import Sede

from .capacidad import estado_capacidad
from .models import HistorialEstado, Pedido

DIAS_PERMITIDOS = (7, 14, 30)
ESTADOS_EN_COCINA = ('recibido', 'en_preparacion')


def _pedidos(sede=None):
    pedidos = Pedido.objects.all()
    return pedidos.filter(sede=sede) if sede else pedidos


def tiempo_promedio_entrega(entregados):
    """Minutos promedio entre que se creó el pedido y se entregó; None si no hay entregas.

    La hora de entrega sale del historial de estados (HU43); si el pedido no lo tiene,
    se usa su última actualización.
    """
    entregados = list(entregados)
    if not entregados:
        return None
    fin_por_pedido = dict(
        HistorialEstado.objects
        .filter(pedido__in=entregados, estado='entregado')
        .values_list('pedido_id', 'entrada')
    )
    minutos = [
        (fin_por_pedido.get(p.pk, p.updated_at) - p.created_at).total_seconds() / 60
        for p in entregados
    ]
    return round(sum(minutos) / len(minutos))


def indicadores_del_dia(hoy=None, sede=None):
    """Pedidos, ventas, cancelaciones y tiempo promedio de entrega de los pedidos de hoy."""
    hoy = hoy or timezone.localdate()
    del_dia = _pedidos(sede).filter(created_at__date=hoy)
    ventas = del_dia.exclude(estado='cancelado').aggregate(total=Sum('total'))['total']
    return {
        'pedidos': del_dia.count(),
        'ventas': ventas or Decimal('0'),
        'cancelaciones': del_dia.filter(estado='cancelado').count(),
        'tiempo_promedio': tiempo_promedio_entrega(del_dia.filter(estado='entregado')),
    }


def ventas_por_dia(dias=7, hoy=None, sede=None):
    """Pedidos y ventas de cada uno de los últimos `dias` días (incluido hoy), con ceros donde no hubo."""
    hoy = hoy or timezone.localdate()
    inicio = hoy - timedelta(days=dias - 1)
    filas = (
        _pedidos(sede)
        .exclude(estado='cancelado')
        .filter(created_at__date__gte=inicio, created_at__date__lte=hoy)
        .annotate(dia=TruncDate('created_at'))
        .values('dia')
        .annotate(pedidos=Count('id'), ventas=Sum('total'))
    )
    por_dia = {f['dia']: f for f in filas}
    resultado = []
    for i in range(dias):
        dia = inicio + timedelta(days=i)
        fila = por_dia.get(dia)
        resultado.append({
            'fecha': dia,
            'etiqueta': f'{dia:%d/%m}',
            'pedidos': fila['pedidos'] if fila else 0,
            'ventas': fila['ventas'] if fila else Decimal('0'),
        })
    return resultado


def pedidos_por_hora(hoy=None, sede=None):
    """Cuántos pedidos (sin cancelados) entraron en cada hora del día de hoy: 24 filas."""
    hoy = hoy or timezone.localdate()
    cuenta = [0] * 24
    momentos = (
        _pedidos(sede)
        .exclude(estado='cancelado')
        .filter(created_at__date=hoy)
        .values_list('created_at', flat=True)
    )
    for momento in momentos:
        cuenta[timezone.localtime(momento).hour] += 1
    return [{'hora': h, 'etiqueta': f'{h:02d}h', 'pedidos': n} for h, n in enumerate(cuenta)]


def ocupacion_por_sede(momento=None, sede=None):
    """Ocupación de la cocina de cada sede activa en su franja actual (usa el estado de HU28).

    Sin tope configurado no hay porcentaje: solo se informa cuántos pedidos están en cocina.
    """
    momento = momento or timezone.localtime()
    sedes = Sede.objects.filter(is_active=True).order_by('name')
    if sede:
        sedes = sedes.filter(pk=sede.pk)
    filas = []
    for s in sedes:
        en_cocina = Pedido.objects.filter(sede=s, estado__in=ESTADOS_EN_COCINA).count()
        capacidad = estado_capacidad(s, momento)
        fila = {
            'sede': s.name, 'en_cocina': en_cocina,
            'tope': None, 'ocupados': None, 'porcentaje': None, 'franja': '', 'nivel': 'sin_tope',
        }
        if capacidad is not None:
            tope = capacidad.tope
            fila.update({
                'tope': tope.max_pedidos,
                'ocupados': capacidad.ocupados,
                'porcentaje': capacidad.porcentaje,
                'franja': f'{tope.hora_inicio:%H:%M}–{tope.hora_fin:%H:%M}',
                'nivel': 'lleno' if capacidad.lleno else 'alerta' if capacidad.cerca_del_limite else 'normal',
            })
        filas.append(fila)
    return filas


def datos_dashboard(dias=7, sede=None, momento=None):
    """Todo lo que muestra el dashboard, para el período y la sede elegidos."""
    momento = momento or timezone.localtime()
    hoy = momento.date()
    return {
        'dias': dias,
        'indicadores': indicadores_del_dia(hoy, sede),
        'ventas_dias': ventas_por_dia(dias, hoy, sede),
        'por_hora': pedidos_por_hora(hoy, sede),
        'ocupacion': ocupacion_por_sede(momento, sede),
    }


def datos_graficas(datos):
    """Listas simples (números y textos) para dibujar las gráficas con JavaScript."""
    ocupadas = [o for o in datos['ocupacion'] if o['porcentaje'] is not None]
    return {
        'ventas_dias': {
            'etiquetas': [d['etiqueta'] for d in datos['ventas_dias']],
            'ventas': [float(d['ventas']) for d in datos['ventas_dias']],
            'pedidos': [d['pedidos'] for d in datos['ventas_dias']],
        },
        'por_hora': {
            'etiquetas': [h['etiqueta'] for h in datos['por_hora']],
            'pedidos': [h['pedidos'] for h in datos['por_hora']],
        },
        'ocupacion': {
            'etiquetas': [o['sede'] for o in ocupadas],
            'porcentajes': [o['porcentaje'] for o in ocupadas],
        },
    }
