"""Reportes de ventas para el administrador (HU34).

Ventas por producto, categoría, sede y zona de cobertura, filtrables por sede,
categoría, zona y período. Los pedidos cancelados no cuentan como venta.

La zona no se guarda en el pedido: se calcula con la dirección de entrega y la
zona activa de la sede en el momento del reporte. Los pedidos de mostrador o sin
zona que los cubra van a «Sin zona».
"""
from collections import defaultdict
from decimal import Decimal

from menu.models import ZonaCobertura

from .models import DetallePedido

SIN_ZONA = 'Sin zona'


def _zona_de(pedido, cache):
    if pedido.tipo_entrega != 'domicilio' or pedido.direccion is None:
        return None
    clave = (pedido.sede_id, pedido.direccion_id)
    if clave not in cache:
        cache[clave] = ZonaCobertura.para_direccion(pedido.sede, pedido.direccion)
    return cache[clave]


def _lista_ordenada(diccionario, clave_orden):
    return sorted(diccionario.values(), key=clave_orden, reverse=True)


def reporte_ventas(desde=None, hasta=None, sede=None, categoria=None, zona=None):
    """Devuelve totales y el desglose por producto, categoría, sede y zona."""
    detalles = (
        DetallePedido.objects
        .exclude(pedido__estado='cancelado')
        .select_related('pedido', 'pedido__sede', 'pedido__direccion', 'producto', 'producto__category')
    )
    if desde:
        detalles = detalles.filter(pedido__created_at__date__gte=desde)
    if hasta:
        detalles = detalles.filter(pedido__created_at__date__lte=hasta)
    if sede:
        detalles = detalles.filter(pedido__sede=sede)
    if categoria:
        detalles = detalles.filter(producto__category=categoria)

    cache = {}
    por_producto, por_categoria, por_sede, por_zona = {}, {}, {}, {}
    pedidos_total = set()
    unidades = 0
    ingresos = Decimal('0')

    for d in detalles:
        z = _zona_de(d.pedido, cache)
        if zona and (z is None or z.id != zona.id):
            continue

        pedidos_total.add(d.pedido_id)
        unidades += d.cantidad
        ingresos += d.subtotal

        p = por_producto.setdefault(d.producto_id, {
            'nombre': d.producto.name, 'categoria': d.producto.category.name,
            'cantidad': 0, 'ingresos': Decimal('0'),
        })
        p['cantidad'] += d.cantidad
        p['ingresos'] += d.subtotal

        c = por_categoria.setdefault(d.producto.category_id, {
            'nombre': d.producto.category.name, 'cantidad': 0, 'ingresos': Decimal('0'),
        })
        c['cantidad'] += d.cantidad
        c['ingresos'] += d.subtotal

        s = por_sede.setdefault(d.pedido.sede_id, {
            'nombre': d.pedido.sede.name, 'pedidos': set(), 'ingresos': Decimal('0'),
        })
        s['pedidos'].add(d.pedido_id)
        s['ingresos'] += d.subtotal

        zk = z.id if z else None
        zn = {'nombre': z.nombre, 'sede': z.sede.name} if z else {'nombre': SIN_ZONA, 'sede': ''}
        zo = por_zona.setdefault(zk, {**zn, 'pedidos': set(), 'ingresos': Decimal('0')})
        zo['pedidos'].add(d.pedido_id)
        zo['ingresos'] += d.subtotal

    return {
        'totales': {'pedidos': len(pedidos_total), 'unidades': unidades, 'ingresos': ingresos},
        'por_producto': _lista_ordenada(por_producto, lambda x: x['ingresos']),
        'por_categoria': _lista_ordenada(por_categoria, lambda x: x['ingresos']),
        'por_sede': [
            {**s, 'pedidos': len(s['pedidos'])}
            for s in _lista_ordenada(por_sede, lambda x: x['ingresos'])
        ],
        'por_zona': [
            {**z, 'pedidos': len(z['pedidos'])}
            for z in _lista_ordenada(por_zona, lambda x: x['ingresos'])
        ],
    }
