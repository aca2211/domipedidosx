"""Dashboard del administrador con gráficas de ventas y ocupación de cocina (HU35)."""
from django.shortcuts import render

from menu.models import Sede

from .dashboard import DIAS_PERMITIDOS, datos_dashboard, datos_graficas
from .permissions import rol_requerido


def _entero(valor):
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


@rol_requerido('admin')
def dashboard_admin(request):
    dias = _entero(request.GET.get('dias'))
    if dias not in DIAS_PERMITIDOS:
        dias = DIAS_PERMITIDOS[0]
    sede = Sede.objects.filter(pk=_entero(request.GET.get('sede'))).first()

    datos = datos_dashboard(dias=dias, sede=sede)
    return render(request, 'pedidos/admin/dashboard.html', {
        'sedes': Sede.objects.filter(is_active=True).order_by('name'),
        'dias_permitidos': DIAS_PERMITIDOS,
        'filtros': {'dias': dias, 'sede': sede},
        'datos': datos,
        'indicadores': datos['indicadores'],
        'ocupacion': datos['ocupacion'],
        'graficas': datos_graficas(datos),
    })
