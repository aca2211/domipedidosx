"""python manage.py cargar_demo

Carga el catálogo y los pedidos de demostración. En desarrollo incluye
la demo ampliada y se puede ejecutar varias veces sin duplicar los ejemplos.
"""
from datetime import time, timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from menu.models import (
    Category, Product, ProductOption, Promocion, Sede, SedeProduct,
    TopeCapacidad, ZonaCobertura,
)
from pedidos.cart import COSTO_DOMICILIO
from pedidos.management.datos_demo_ampliados import (
    CATEGORIAS_EXTRA, DIRECCIONES_EXTRA, PEDIDOS_EXTRA, PRODUCTOS_EXTRA,
    SEDES_EXTRA, USUARIOS_EXTRA,
)
from pedidos.models import DetallePedido, HistorialEstado, Pedido
from users.models import Direccion

User = get_user_model()

PASSWORD = 'demo1234'

SEDES = [
    # (nombre, dirección, apertura, cierre)
    ('Sede Centro', 'Cra 5 # 12-30, Centro', time(7, 0), time(23, 0)),
    ('Sede Norte', 'Av 6N # 25-10, Norte', time(10, 0), time(22, 0)),
]

CATEGORIAS = [
    ('Hamburguesas', 'Hamburguesas artesanales con papas'),
    ('Bebidas', 'Bebidas frías y malteadas'),
    ('Acompañamientos', 'Para compartir o acompañar'),
]

PRODUCTOS = [
    # (categoría, nombre, descripción, precio, minutos de preparación)
    ('Hamburguesas', 'Hamburguesa Clásica', 'Carne de res, queso, lechuga y tomate', '18000', 15),
    ('Hamburguesas', 'Hamburguesa Doble Carne', 'Doble carne, doble queso y salsa de la casa', '24000', 18),
    ('Hamburguesas', 'Hamburguesa Pollo Crispy', 'Pollo apanado, lechuga y mayonesa', '20000', 15),
    ('Hamburguesas', 'Hamburguesa Vegetariana', 'Medallón de lentejas, aguacate y tomate', '19000', 15),
    ('Bebidas', 'Limonada Natural', 'Limonada recién exprimida', '6000', 5),
    ('Bebidas', 'Gaseosa', 'Gaseosa personal 400 ml', '4500', 2),
    ('Bebidas', 'Malteada de Chocolate', 'Helado de vainilla y chocolate', '12000', 8),
    ('Acompañamientos', 'Papas Fritas', 'Porción grande con sal marina', '8000', 10),
    ('Acompañamientos', 'Aros de Cebolla', 'Aros apanados con salsa BBQ', '9000', 10),
    ('Acompañamientos', 'Ensalada de la Casa', 'Lechuga, tomate, zanahoria y vinagreta', '10000', 8),
]

# Opciones de personalización (HU10): nombre del producto -> [(tipo, nombre, recargo)]
HAMBURGUESA = [
    ('size', 'Normal', '0'), ('size', 'Grande', '4000'),
    ('addon', 'Tocineta', '3000'), ('addon', 'Queso extra', '2000'),
    ('exclusion', 'Cebolla', '0'), ('exclusion', 'Tomate', '0'), ('exclusion', 'Salsa de la casa', '0'),
]
BEBIDA = [('size', 'Pequeña', '0'), ('size', 'Grande', '3000')]
OPCIONES = {
    'Hamburguesa Clásica': HAMBURGUESA,
    'Hamburguesa Doble Carne': HAMBURGUESA,
    'Hamburguesa Pollo Crispy': HAMBURGUESA,
    'Limonada Natural': BEBIDA,
    'Malteada de Chocolate': BEBIDA,
    'Papas Fritas': [('addon', 'Salsa BBQ', '1500'), ('exclusion', 'Sal', '0')],
}

# Productos agotados en una sede, para mostrar la disponibilidad por sede.
AGOTADOS = {('Sede Norte', 'Malteada de Chocolate')}

USUARIOS = [
    # (usuario, rol, nombre, apellido)
    ('demo_cliente', 'cliente', 'Ana', 'Cliente'),
    ('demo_operador', 'operador', 'Oscar', 'Operador'),
    ('demo_cocina', 'cocina', 'Carla', 'Cocina'),
    ('demo_repartidor', 'repartidor', 'Rafael', 'Repartidor'),
    ('demo_admin', 'admin', 'Adriana', 'Admin'),
]

PEDIDOS = [
    # (sede, estado, entrega, pago, observaciones, [(producto, cantidad)], minutos atrás)
    ('Sede Centro', 'recibido', 'domicilio', 'efectivo', 'Sin cebolla, por favor',
     [('Hamburguesa Clásica', 2), ('Gaseosa', 2)], 4),
    ('Sede Centro', 'recibido', 'mostrador', 'tarjeta', '',
     [('Hamburguesa Pollo Crispy', 1), ('Limonada Natural', 1)], 9),
    ('Sede Centro', 'en_preparacion', 'domicilio', 'transferencia', 'Llamar al llegar',
     [('Hamburguesa Doble Carne', 1), ('Papas Fritas', 1), ('Malteada de Chocolate', 1)], 18),
    ('Sede Centro', 'listo', 'mostrador', 'efectivo', '',
     [('Hamburguesa Vegetariana', 1), ('Ensalada de la Casa', 1)], 27),
    ('Sede Centro', 'entregado', 'domicilio', 'tarjeta', '',
     [('Hamburguesa Clásica', 1), ('Aros de Cebolla', 1)], 45),
    ('Sede Centro', 'cancelado', 'domicilio', 'efectivo', 'Cambié de opinión',
     [('Papas Fritas', 1)], 35),
    ('Sede Norte', 'recibido', 'mostrador', 'efectivo', '',
     [('Hamburguesa Clásica', 1), ('Gaseosa', 1)], 6),
]


class Command(BaseCommand):
    help = 'Carga datos de demostración (sedes, menú, usuarios por rol y pedidos de ejemplo).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reiniciar-pedidos', action='store_true',
            help='Borra los pedidos del cliente demo y los vuelve a crear.',
        )
        parser.add_argument(
            '--ocultar-otros', action='store_true',
            help='Marca como no disponibles los productos que no son del demo (por ejemplo, '
                 'datos de prueba anteriores) para que el menú quede limpio. No borra nada.',
        )
        parser.add_argument(
            '--ampliado', action='store_true',
            help='Carga la demo ampliada aunque DEBUG=False (útil en producción).',
        )
        parser.add_argument(
            '--force', action='store_true',
            help='Permite correr el comando con DEBUG=False (no lo uses en producción).',
        )

    def handle(self, *args, **options):
        if not settings.DEBUG and not options['force']:
            raise CommandError(
                'cargar_demo crea usuarios con contraseña conocida y solo debe usarse en desarrollo '
                '(DEBUG=True). Si de verdad lo necesitas, agrega --force.'
            )
        self.ampliado = settings.DEBUG or options['ampliado']
        with transaction.atomic():
            sedes = self._sedes()
            productos = self._menu(sedes)
            # Completar las fotos del catálogo demo.
            archivo_fotos = Path(__file__).with_name('fotos_demo.json')
            fotos = json.loads(archivo_fotos.read_text(encoding='utf-8'))
            for nombre, enlace in fotos.items():
                Product.objects.filter(name=nombre, image='', image_url='').update(
                    image_url=enlace,
                )
            if options['ocultar_otros']:
                self._ocultar_otros(productos)
            usuarios = self._usuarios()
            self._direccion(usuarios['demo_cliente'])
            self._pedidos(usuarios, sedes, productos, options['reiniciar_pedidos'])
            if self.ampliado:
                self._pedidos_extra(usuarios, sedes, productos, self._reglas(sedes, productos))
        self._resumen()

    # ---------- sedes, categorías y productos ----------
    def _sedes(self):
        sedes = {}
        filas = SEDES + SEDES_EXTRA if self.ampliado else SEDES
        for nombre, direccion, apertura, cierre in filas:
            sede, _ = Sede.objects.get_or_create(
                name=nombre,
                defaults={'address': direccion, 'opening_time': apertura, 'closing_time': cierre},
            )
            sedes[nombre] = sede
        self.stdout.write(f'Sedes: {len(sedes)}')
        return sedes

    def _menu(self, sedes):
        categorias = {
            nombre: Category.objects.get_or_create(name=nombre, defaults={'description': desc})[0]
            for nombre, desc in (CATEGORIAS + CATEGORIAS_EXTRA if self.ampliado else CATEGORIAS)
        }
        productos = {}
        for categoria, nombre, descripcion, precio, minutos in PRODUCTOS:
            producto, _ = Product.objects.get_or_create(
                name=nombre,
                defaults={
                    'category': categorias[categoria], 'description': descripcion,
                    'price': Decimal(precio), 'prep_time_minutes': minutos,
                },
            )
            productos[nombre] = producto
            for nombre_sede, sede in sedes.items():
                SedeProduct.objects.get_or_create(
                    sede=sede, product=producto,
                    defaults={'is_available': (nombre_sede, nombre) not in AGOTADOS},
                )
        opciones = OPCIONES.copy()
        if self.ampliado:
            self._menu_extra(sedes, categorias, productos, opciones)
        self.stdout.write(f'Categorías: {len(categorias)} · Productos: {len(productos)}')
        self._opciones(productos, opciones)
        return productos

    def _menu_extra(self, sedes, categorias, productos, opciones):
        stock_especial = {
            ('Sede Norte', 'Nuggets de Pollo'): 2,
            ('Sede San Antonio', 'Helado de Vainilla'): 0,
        }
        for categoria, filas in PRODUCTOS_EXTRA.items():
            for nombre, descripcion, precio, minutos, sucursales in filas:
                producto, _ = Product.objects.get_or_create(
                    name=nombre,
                    defaults={
                        'category': categorias[categoria], 'description': descripcion,
                        'price': precio, 'prep_time_minutes': minutos,
                    },
                )
                productos[nombre] = producto
                for sucursal in sucursales:
                    nombre_sede = f'Sede {sucursal}'
                    stock = stock_especial.get((nombre_sede, nombre), 24)
                    SedeProduct.objects.get_or_create(
                        sede=sedes[nombre_sede], product=producto,
                        defaults={'stock': stock, 'stock_minimo': 5, 'is_available': stock > 0},
                    )

        opciones.update({
            'Hamburguesa BBQ': [
                ('size', 'Normal', 0), ('size', 'Grande', 4500),
                ('addon', 'Tocineta', 3000), ('addon', 'Queso extra', 2000),
                ('exclusion', 'Cebolla crocante', 0), ('exclusion', 'Salsa BBQ', 0),
            ],
            'Arepa de carne': [
                ('size', 'Normal', 0), ('size', 'Grande', 3500),
                ('addon', 'Queso extra', 2000), ('addon', 'Guacamole', 2500),
                ('exclusion', 'Queso rallado', 0),
            ],
            'Perro Especial': [
                ('size', 'Normal', 0), ('size', 'Grande', 3500),
                ('addon', 'Tocineta', 3000), ('exclusion', 'Salsas', 0),
            ],
            'Limonada de Coco': [('size', '300 ml', 0), ('size', '500 ml', 3500)],
            'Alitas BBQ': [('size', '6 alitas', 0), ('size', '10 alitas', 9500)],
            'Combo Clásico': [
                ('size', 'Normal', 0), ('size', 'Papas y bebida grandes', 5000),
                ('addon', 'Aros de cebolla', 4500), ('addon', 'Yuca frita', 4000),
            ],
            'Combo Pollo Crispy': [
                ('size', 'Normal', 0), ('size', 'Bebida grande', 3000),
                ('addon', 'Papas criollas', 4000), ('addon', 'Salsa BBQ', 1500),
            ],
        })
        opciones['Papas Fritas'] = [
            *opciones['Papas Fritas'], ('size', 'Normal', 0), ('size', 'Grande', 3000),
        ]

    def _opciones(self, productos, opciones_por_producto):
        total = 0
        for nombre, opciones in opciones_por_producto.items():
            for tipo, nombre_opcion, recargo in opciones:
                ProductOption.objects.get_or_create(
                    product=productos[nombre], kind=tipo, name=nombre_opcion,
                    defaults={'extra_price': Decimal(recargo)},
                )
                total += 1
        self.stdout.write(f'Opciones de producto: {total}')

    def _ocultar_otros(self, productos):
        """Oculta del menú los productos que no son del demo, sin borrarlos (pueden tener pedidos)."""
        ocultos = (
            SedeProduct.objects.filter(is_available=True)
            .exclude(product__in=productos.values())
            .update(is_available=False)
        )
        self.stdout.write(f'Productos ajenos al demo ocultados del menú: {ocultos}')

    # ---------- usuarios ----------
    def _usuarios(self):
        usuarios = {}
        filas = USUARIOS + USUARIOS_EXTRA if self.ampliado else USUARIOS
        for username, rol, nombre, apellido in filas:
            usuario, creado = User.objects.get_or_create(
                username=username,
                defaults={
                    'role': rol, 'first_name': nombre, 'last_name': apellido,
                    'email': f'{username}@demo.com', 'phone': '3001234567',
                },
            )
            if usuario.role != rol:
                raise CommandError(f'La cuenta {username} ya existe con un rol distinto.')
            if creado:
                usuario.set_password(PASSWORD)
            if rol == 'admin':
                usuario.is_staff = usuario.is_superuser = True
            elif rol == 'operador':
                usuario.is_staff = True  # el panel del operador enlaza al admin (menú y pedidos)
            usuario.save()
            usuarios[username] = usuario
            if rol == 'operador':
                self._permisos_operador(usuario)
        if self.ampliado:
            for username, usuario in usuarios.items():
                if usuario.role in ('operador', 'cocina', 'repartidor') and usuario.sede_id is None:
                    sede = 'Sede Norte' if username.endswith('2') else 'Sede Centro'
                    usuario.sede = Sede.objects.get(name=sede)
                    usuario.save(update_fields=['sede'])
        self.stdout.write(f'Usuarios demo: {len(usuarios)}')
        return usuarios

    def _permisos_operador(self, operador):
        """El operador gestiona el menú y consulta los pedidos, nada más."""
        permisos = Permission.objects.filter(content_type__app_label='menu') | Permission.objects.filter(
            content_type__app_label='pedidos', codename__in=['view_pedido', 'view_detallepedido'],
        )
        operador.user_permissions.set(permisos)

    def _direccion(self, cliente):
        Direccion.objects.get_or_create(
            user=cliente, label='Casa',
            defaults={
                'address': 'Calle 10 # 4-25, Apto 301', 'details': 'Portería 24 h',
                'is_default': not Direccion.objects.filter(user=cliente, is_default=True).exists(),
            },
        )

    # ---------- pedidos de ejemplo ----------
    def _pedidos(self, usuarios, sedes, productos, reiniciar):
        cliente = usuarios['demo_cliente']
        if reiniciar:
            Pedido.objects.filter(cliente=cliente).delete()
        anteriores = Pedido.objects.filter(cliente=cliente)
        if not settings.DEBUG and anteriores.exists():
            self.stdout.write('Pedidos de ejemplo: ya existen, no se duplican.')
            return
        existentes = {
            (
                pedido.sede_id, pedido.tipo_entrega, pedido.metodo_pago, pedido.observaciones,
                frozenset((detalle.producto_id, detalle.cantidad) for detalle in pedido.detalles.all()),
            )
            for pedido in anteriores.prefetch_related('detalles')
        }

        direccion = Direccion.objects.filter(user=cliente, label='Casa').order_by('pk').first()
        ahora = timezone.localtime()
        # Los pedidos de "hoy": ninguno se fecha antes de las 00:01, aunque corras esto de madrugada.
        inicio_dia = ahora.replace(hour=0, minute=1, second=0, microsecond=0)

        nuevos = 0
        for nombre_sede, estado, entrega, pago, notas, items, minutos in PEDIDOS:
            sede = sedes[nombre_sede]
            lineas = [(productos[nombre], cantidad) for nombre, cantidad in items]
            clave = (sede.pk, entrega, pago, notas, frozenset((p.pk, c) for p, c in lineas))
            if clave in existentes:
                continue
            subtotal = sum((p.price * c for p, c in lineas), Decimal('0'))
            costo = COSTO_DOMICILIO if entrega == 'domicilio' else Decimal('0')
            pedido = Pedido.objects.create(
                cliente=cliente, creado_por=usuarios['demo_operador'] if entrega == 'mostrador' else cliente,
                sede=sede, tipo_entrega=entrega,
                direccion=direccion if entrega == 'domicilio' else None,
                metodo_pago=pago, observaciones=notas,
                subtotal=subtotal, costo_domicilio=costo, total=subtotal + costo, estado=estado,
            )
            DetallePedido.objects.bulk_create([
                DetallePedido(
                    pedido=pedido, producto=p, cantidad=c,
                    precio_unitario=p.price, subtotal=p.price * c,
                )
                for p, c in lineas
            ])
            momento = max(ahora - timedelta(minutes=minutos), inicio_dia)
            Pedido.objects.filter(pk=pedido.pk).update(created_at=momento)
            nuevos += 1
        self.stdout.write(f'Pedidos de ejemplo base nuevos: {nuevos}')

    def _reglas(self, sedes, productos):
        for sucursal, nombre, barrios, tarifa, minimo, minutos in (
            ('Sur', 'Demo Sur cercana', 'El Limonar, Capri', 5000, 15000, 22),
            ('Sur', 'Demo Sur extendida', 'Ciudad Jardín, Pance', 8500, 25000, 38),
            ('San Antonio', 'Demo San Antonio cercana', 'San Antonio, El Peñón', 4500, 12000, 18),
            ('San Antonio', 'Demo San Antonio extendida', 'San Cayetano, Arboledas', 6500, 20000, 28),
        ):
            ZonaCobertura.objects.get_or_create(
                sede=sedes[f'Sede {sucursal}'], nombre=nombre,
                defaults={
                    'barrios': barrios, 'tarifa_domicilio': tarifa,
                    'pedido_minimo': minimo, 'tiempo_estimado_min': minutos,
                },
            )

        sur = sedes['Sede Sur']
        if not TopeCapacidad.objects.filter(
            sede=sur, is_active=True, hora_inicio__lt=time(14), hora_fin__gt=time(12),
        ).exists():
            TopeCapacidad.objects.get_or_create(
                sede=sur, hora_inicio=time(12), hora_fin=time(14),
                defaults={'max_pedidos': 20, 'umbral_alerta': 80},
            )

        hoy = timezone.localdate()
        filas = [
            ('Demo · Combo vigente', 'Sur', 'Combo Pollo Crispy', {'descuento_pct': 10}),
            ('Demo · Promoción vencida', 'Centro', 'Yuca Frita',
             {'descuento_pct': 10, 'vigente_hasta': hoy - timedelta(days=1)}),
            ('Demo · Cupo diario', 'Norte', 'Té Frío de Durazno',
             {'descuento_pct': 10, 'cupo_diario': 1}),
        ]
        promos = {}
        for nombre, sucursal, producto, opciones in filas:
            promo, creada = Promocion.objects.get_or_create(
                nombre=nombre, defaults={'tipo': 'descuento', **opciones},
            )
            if creada:
                promo.sedes.add(sedes[f'Sede {sucursal}'])
                promo.productos.add(productos[producto])
            promos[nombre] = promo
        return promos

    def _pedidos_extra(self, usuarios, sedes, productos, promos):
        direcciones = {
            ('demo_cliente', 'Casa'): Direccion.objects.filter(
                user=usuarios['demo_cliente'], label='Casa',
            ).order_by('pk').first(),
        }
        for username, etiqueta, calle, lat, lng in DIRECCIONES_EXTRA:
            usuario = usuarios[username]
            direccion, _ = Direccion.objects.get_or_create(
                user=usuario, label=etiqueta,
                defaults={
                    'address': calle, 'latitude': lat, 'longitude': lng,
                    'is_default': not Direccion.objects.filter(user=usuario, is_default=True).exists(),
                },
            )
            direcciones[username, etiqueta] = direccion

        ahora = timezone.localtime()
        inicio_dia = ahora.replace(hour=0, minute=0, second=0, microsecond=0)
        nuevos = 0
        for clave, username, sucursal, estado, entrega, etiqueta, nombre, cantidad, pago, minutos in PEDIDOS_EXTRA:
            cliente = usuarios[username]
            nota = f'Demo ampliada {clave}'
            if Pedido.objects.filter(cliente=cliente, observaciones=nota).exists():
                continue

            sede = sedes[f'Sede {sucursal}']
            producto = productos[nombre]
            direccion = direcciones[username, etiqueta] if etiqueta else None
            repartidor = usuarios['demo_repartidor2'] if clave in ('A02', 'A03') else None
            if estado == 'en_camino' and (
                not repartidor.is_active or not repartidor.disponible
                or repartidor.sede_id not in (None, sede.pk)
                or Pedido.objects.filter(repartidor=repartidor, estado='en_camino').exists()
            ):
                continue

            momento = max(ahora - timedelta(minutes=minutos), inicio_dia)
            zona = ZonaCobertura.para_direccion(sede, direccion) if direccion else None
            costo = zona.tarifa_domicilio if zona else (COSTO_DOMICILIO if direccion else Decimal('0'))
            subtotal = producto.price * cantidad
            promocion = promos.get('Demo · Cupo diario') if clave == 'A08' else None
            if promocion and not promocion.aplica_a(sede, [producto.pk], fecha=momento.date()):
                promocion = None
            total = promocion.calcular_total(subtotal) + costo if promocion else subtotal + costo

            ubicacion = {}
            if estado == 'en_camino':
                ubicacion = {
                    'repartidor_lat': Decimal('3.459000'),
                    'repartidor_lng': Decimal('-76.531100'),
                    'ubicacion_actualizada_en': momento,
                }
            autor = usuarios['demo_operador2' if sucursal == 'Norte' else 'demo_operador']
            pedido = Pedido.objects.create(
                cliente=cliente, creado_por=autor if entrega == 'mostrador' else cliente,
                sede=sede, estado=estado, tipo_entrega=entrega, direccion=direccion,
                repartidor=repartidor, promocion=promocion, metodo_pago=pago,
                observaciones=nota, subtotal=subtotal, costo_domicilio=costo, total=total,
                tiempo_estimado=zona.tiempo_estimado_min if zona else 30,
                **ubicacion,
            )
            DetallePedido.objects.create(
                pedido=pedido, producto=producto, cantidad=cantidad,
                precio_unitario=producto.price, subtotal=subtotal,
            )
            Pedido.objects.filter(pk=pedido.pk).update(created_at=momento, updated_at=momento)
            etapas = ['recibido']
            while etapas[-1] != estado:
                anterior = etapas[-1]
                if estado == 'cancelado':
                    siguiente = 'cancelado'
                elif anterior == 'listo' and entrega == 'mostrador':
                    siguiente = 'entregado'
                else:
                    siguiente = Pedido.TRANSICIONES[anterior]
                etapas.append(siguiente)
            HistorialEstado.objects.bulk_create([
                HistorialEstado(
                    pedido=pedido, estado=etapa,
                    entrada=max(momento - timedelta(minutes=len(etapas) - 1 - indice), inicio_dia),
                )
                for indice, etapa in enumerate(etapas)
            ])
            nuevos += 1
        self.stdout.write(f'Pedidos de la demo ampliada nuevos: {nuevos}')

    def _resumen(self):
        self.stdout.write(self.style.SUCCESS('\nDatos de demostración listos.'))
        self.stdout.write(f'Contraseña de todos los usuarios demo: {PASSWORD}')
        filas = USUARIOS + USUARIOS_EXTRA if self.ampliado else USUARIOS
        for username, rol, _, _ in filas:
            self.stdout.write(f'  {rol:<9} {username}')