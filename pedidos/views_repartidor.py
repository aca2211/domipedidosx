"""Panel del repartidor, registro de entrega (HU23) y ubicación en tiempo real (HU37)."""
import json
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .models import Pedido
from .permissions import rol_requerido
from .services import EntregaError, registrar_entrega


@rol_requerido('repartidor')
def panel_repartidor(request):
    """Lista los pedidos en camino asignados al repartidor y los entregados hoy (HU23)."""
    en_camino = (
        Pedido.objects
        .filter(repartidor=request.user, estado='en_camino')
        .select_related('cliente', 'sede', 'direccion')
        .prefetch_related('detalles__producto')
        .order_by('updated_at', 'id')
    )
    entregados_hoy = (
        Pedido.objects
        .filter(repartidor=request.user, estado='entregado', updated_at__date=timezone.localdate())
        .select_related('cliente', 'sede', 'direccion')
        .order_by('-updated_at', '-id')
    )
    return render(request, 'pedidos/repartidor/panel.html', {
        'en_camino': en_camino,
        'entregados_hoy': entregados_hoy,
    })


@rol_requerido('repartidor')
@require_POST
def marcar_entregado(request, pk):
    """Registra la entrega de un pedido asignado al repartidor (HU23)."""
    get_object_or_404(Pedido, pk=pk, repartidor=request.user)
    try:
        pedido = registrar_entrega(pk, request.user)
    except EntregaError as e:
        messages.error(request, str(e))
    else:
        messages.success(request, f'Pedido #{pedido.pk} marcado como entregado.')
    return redirect('repartidor_panel')


@rol_requerido('repartidor')
@require_POST
def actualizar_ubicacion_repartidor(request, pk):
    """Recibe las coordenadas GPS del repartidor para un pedido en camino (HU37)."""
    pedido = get_object_or_404(Pedido, pk=pk, repartidor=request.user)
    if pedido.estado != 'en_camino':
        return JsonResponse({'error': 'El pedido no está en camino.'}, status=400)

    try:
        datos = json.loads(request.body.decode('utf-8')) if request.body else request.POST
        lat = Decimal(str(datos.get('lat', '')))
        lng = Decimal(str(datos.get('lng', '')))
    except (ValueError, TypeError, InvalidOperation, json.JSONDecodeError):
        return JsonResponse({'error': 'Coordenadas inválidas.'}, status=400)

    if not (Decimal('-90') <= lat <= Decimal('90') and Decimal('-180') <= lng <= Decimal('180')):
        return JsonResponse({'error': 'Coordenadas fuera de rango.'}, status=400)

    ahora = timezone.now()
    pedido.repartidor_lat = lat.quantize(Decimal('0.000001'))
    pedido.repartidor_lng = lng.quantize(Decimal('0.000001'))
    pedido.ubicacion_actualizada_en = ahora
    pedido.save(update_fields=['repartidor_lat', 'repartidor_lng', 'ubicacion_actualizada_en', 'updated_at'])

    return JsonResponse({
        'ok': True,
        'pedido_id': pedido.pk,
        'lat': float(pedido.repartidor_lat),
        'lng': float(pedido.repartidor_lng),
        'actualizado_en': timezone.localtime(ahora).strftime('%H:%M:%S'),
    })


@login_required
@require_GET
def consultar_ubicacion_repartidor(request, pk):
    """Devuelve la última ubicación conocida del repartidor para un pedido (HU37)."""
    pedido = get_object_or_404(Pedido, pk=pk)
    es_dueno = pedido.cliente_id == request.user.id
    es_repartidor = pedido.repartidor_id == request.user.id
    es_staff = getattr(request.user, 'role', '') in ('admin', 'operador') or request.user.is_staff

    if not (es_dueno or es_repartidor or es_staff):
        return JsonResponse({'error': 'No autorizado.'}, status=403)

    tiene_ubicacion = pedido.repartidor_lat is not None and pedido.repartidor_lng is not None
    actualizado = (
        timezone.localtime(pedido.ubicacion_actualizada_en).strftime('%H:%M:%S')
        if pedido.ubicacion_actualizada_en else None
    )
    return JsonResponse({
        'pedido_id': pedido.pk,
        'estado': pedido.estado,
        'tiene_ubicacion': tiene_ubicacion,
        'lat': float(pedido.repartidor_lat) if tiene_ubicacion else None,
        'lng': float(pedido.repartidor_lng) if tiene_ubicacion else None,
        'actualizado_en': actualizado,
        'repartidor': (
            pedido.repartidor.get_full_name() or pedido.repartidor.username
            if pedido.repartidor else None
        ),
    })