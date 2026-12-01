"""Vista de reportes de ventas para el administrador (HU34)."""
from django.shortcuts import render
from django.utils.dateparse import parse_date

from menu.models import Category, Sede, ZonaCobertura

from .permissions import rol_requerido
from .reportes_ventas import reporte_ventas


def _fecha(valor):
    """Fecha AAAA-MM-DD válida o None. Acepta también que el parámetro no venga."""
    if not valor:
        return None
    try:
        return parse_date(valor)
    except ValueError:
        return None


def _id(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


@rol_requerido('admin')
def reportes_ventas(request):
    desde = _fecha(request.GET.get('desde'))
    hasta = _fecha(request.GET.get('hasta'))
    sede = Sede.objects.filter(pk=_id(request.GET.get('sede'))).first()
    categoria = Category.objects.filter(pk=_id(request.GET.get('categoria'))).first()
    zona = ZonaCobertura.objects.filter(pk=_id(request.GET.get('zona'))).select_related('sede').first()

    error = None
    reporte = None
    if desde and hasta and desde > hasta:
        error = 'La fecha «Desde» no puede ser posterior a «Hasta».'
    else:
        reporte = reporte_ventas(desde=desde, hasta=hasta, sede=sede, categoria=categoria, zona=zona)

    return render(request, 'pedidos/admin/reportes_ventas.html', {
        'sedes': Sede.objects.filter(is_active=True).order_by('name'),
        'categorias': Category.objects.order_by('name'),
        'zonas': ZonaCobertura.objects.filter(is_active=True).select_related('sede').order_by('sede__name', 'nombre'),
        'filtros': {
            'desde': desde, 'hasta': hasta, 'sede': sede, 'categoria': categoria, 'zona': zona,
        },
        'reporte': reporte,
        'error': error,
    })
