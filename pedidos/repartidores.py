"""Disponibilidad de repartidores y sugerencia del más indicado (HU42).

Un repartidor está en uno de tres estados:
  - «En entrega»:    tiene al menos un pedido en camino (se deduce de los pedidos).
  - «No disponible»: el operador lo marcó fuera de turno o en descanso (campo `disponible`).
  - «Disponible»:    marcado disponible y sin pedidos en camino; es el único que se sugiere.

Entre los disponibles se sugiere al que lleva menos entregas hoy, para repartir el trabajo;
si empatan, al que lleva más rato libre (su última entrega fue hace más tiempo).
"""
from datetime import datetime, timezone as zona_utc

from django.contrib.auth import get_user_model
from django.db.models import Count, Max, Q
from django.utils import timezone

from .models import Pedido

User = get_user_model()

_ANTES_DE_TODO = datetime(1970, 1, 1, tzinfo=zona_utc.utc)

ETIQUETAS = {
    'disponible': 'Disponible',
    'en_entrega': 'En entrega',
    'no_disponible': 'No disponible',
}


def repartidores_de_la_sede(sede):
    """Repartidores activos que pueden trabajar en la sede: los suyos y los que no tienen sede fija."""
    return (
        User.objects
        .filter(role='repartidor', is_active=True)
        .filter(Q(sede=sede) | Q(sede__isnull=True))
        .order_by('first_name', 'username')
    )


def estado_repartidores(sede, hoy=None):
    """Estado de cada repartidor de la sede, con sus entregas de hoy."""
    hoy = hoy or timezone.localdate()
    repartidores = list(repartidores_de_la_sede(sede))
    ids = [r.pk for r in repartidores]

    en_camino = dict(
        Pedido.objects
        .filter(estado='en_camino', repartidor_id__in=ids)
        .values('repartidor_id').annotate(n=Count('id'))
        .values_list('repartidor_id', 'n')
    )
    entregados = {
        f['repartidor_id']: f
        for f in (
            Pedido.objects
            .filter(estado='entregado', repartidor_id__in=ids, updated_at__date=hoy)
            .values('repartidor_id').annotate(n=Count('id'), ultima=Max('updated_at'))
        )
    }

    filas = []
    for r in repartidores:
        en_entrega = en_camino.get(r.pk, 0)
        hechos = entregados.get(r.pk)
        if en_entrega:
            estado = 'en_entrega'
        elif not r.disponible:
            estado = 'no_disponible'
        else:
            estado = 'disponible'
        filas.append({
            'usuario': r,
            'nombre': r.get_full_name() or r.username,
            'estado': estado,
            'etiqueta': ETIQUETAS[estado],
            'disponible': r.disponible,
            'en_entrega': en_entrega,
            'entregas_hoy': hechos['n'] if hechos else 0,
            'ultima_entrega': hechos['ultima'] if hechos else None,
        })
    return filas


def repartidor_sugerido(sede, hoy=None):
    """El repartidor disponible al que conviene asignarle el próximo pedido, o None si no hay."""
    libres = [f for f in estado_repartidores(sede, hoy) if f['estado'] == 'disponible']
    if not libres:
        return None
    elegido = min(libres, key=lambda f: (
        f['entregas_hoy'],
        f['ultima_entrega'] is not None,
        f['ultima_entrega'] or _ANTES_DE_TODO,
        f['usuario'].pk,
    ))
    return elegido['usuario']
