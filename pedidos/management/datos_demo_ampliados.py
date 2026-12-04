"""Catálogo y escenarios adicionales para la demo de desarrollo."""
from datetime import time

SEDES_EXTRA = [
    ('Sede Sur', 'Calle 16 # 66-40, El Limonar', time(8), time(23)),
    ('Sede San Antonio', 'Calle 2 # 9-24, San Antonio', time(8), time(22)),
]

CATEGORIAS_EXTRA = [
    ('Arepas con todo', 'Arepas de maíz con rellenos de la casa'),
    ('Perros calientes', 'Perros con salsas y acompañamientos'),
    ('Pollo', 'Pollo para compartir o acompañar'),
    ('Postres', 'Algo dulce para cerrar el pedido'),
    ('Combos', 'Platos con bebida o acompañamiento'),
    ('Sushi', 'Rollos y nigiris preparados al momento'),
]

# Las sedes se indican por el final de su nombre. Sur y San Antonio
# tienen productos de prueba exclusivos para verificar el filtro del menú.
PRODUCTOS_EXTRA = {
    'Sushi': [
        ('Roll de Salmón', 'Ocho piezas con salmón y aguacate', 28500, 16, ('Centro', 'Norte')),
        ('California Roll', 'Ocho piezas con surimi, pepino y aguacate', 24500, 14, ('Centro', 'Norte')),
        ('Nigiri de Salmón', 'Dos piezas de salmón sobre arroz', 13500, 10, ('Centro', 'Norte')),
        ('Roll Tempura de Camarón', 'Ocho piezas de camarón crocante', 32500, 18, ('Centro', 'Norte')),
    ],
    'Hamburguesas': [
        ('Hamburguesa BBQ', 'Carne, cebolla crocante y salsa BBQ', 23000, 17, ('Centro', 'Norte', 'Sur')),
        ('Hamburguesa Ranchera', 'Carne, tocineta, queso y salsa ranchera', 25000, 18, ('Sur', 'San Antonio')),
    ],
    'Bebidas': [
        ('Limonada de Coco', 'Limonada cremosa servida fría', 9500, 6, ('Centro', 'Sur', 'San Antonio')),
        ('Té Frío de Durazno', 'Té con durazno y hielo', 7000, 4, ('Norte', 'Sur')),
    ],
    'Acompañamientos': [
        ('Yuca Frita', 'Yuca crocante con alioli', 8500, 10, ('Centro', 'Sur', 'San Antonio')),
        ('Papas Criollas', 'Papas criollas con sal y limón', 9000, 12, ('Norte', 'Sur')),
    ],
    'Arepas con todo': [
        ('Arepa de carne', 'Carne desmechada y queso rallado', 14500, 12, ('Centro', 'Sur', 'San Antonio')),
        ('Arepa de Pollo', 'Pollo desmechado con aguacate', 14500, 12, ('Centro', 'Sur')),
        ('Arepa Vegetariana', 'Frijoles, aguacate y pico de gallo', 13000, 10, ('Norte', 'San Antonio')),
        ('Arepa Mixta', 'Rellena de carne, pollo y queso', 17500, 15, ('Sur',)),
    ],
    'Perros calientes': [
        ('Perro Clásico', 'Salchicha, papitas y salsas', 11500, 9, ('Centro', 'Norte')),
        ('Perro Especial', 'Salchicha, tocineta y queso', 16000, 12, ('Centro', 'Sur')),
        ('Perro Ranchero', 'Salchicha ahumada, maíz y salsa de ajo', 17500, 13, ('San Antonio',)),
    ],
    'Pollo': [
        ('Alitas BBQ', 'Seis alitas bañadas en salsa BBQ', 21000, 18, ('Centro', 'Norte', 'Sur')),
        ('Nuggets de Pollo', 'Ocho nuggets con salsa de la casa', 15000, 12, ('Centro', 'Norte')),
        ('Tiras de Pollo', 'Tiras apanadas con salsa de ajo', 18000, 14, ('Sur', 'San Antonio')),
        ('Pollo al Limón', 'Pollo a la plancha con limón', 22000, 19, ('San Antonio',)),
    ],
    'Postres': [
        ('Brownie con Helado', 'Brownie de chocolate con helado de vainilla', 12000, 8, ('Centro', 'San Antonio')),
        ('Tres Leches', 'Torta húmeda con crema', 10000, 5, ('Norte', 'Sur')),
        ('Helado de Vainilla', 'Dos bolas de helado con salsa de chocolate', 8000, 5, ('Norte', 'San Antonio')),
    ],
    'Combos': [
        ('Combo Clásico', 'Hamburguesa, papas y gaseosa', 28500, 18, ('Centro', 'Norte')),
        ('Combo Pollo Crispy', 'Pollo crispy, acompañamiento y bebida', 30000, 20, ('Sur', 'San Antonio')),
    ],
}

USUARIOS_EXTRA = [
    ('demo_cliente2', 'cliente', 'Laura', 'Cliente'),
    ('demo_operador2', 'operador', 'Mateo', 'Operador'),
    ('demo_cocina2', 'cocina', 'Valeria', 'Cocina'),
    ('demo_repartidor2', 'repartidor', 'Diego', 'Repartidor'),
    ('demo_admin2', 'admin', 'Lucía', 'Admin'),
]

DIRECCIONES_EXTRA = [
    ('demo_cliente', 'Casa Sur', 'Calle 16 # 66-40, El Limonar', '3.390600', '-76.543800'),
    ('demo_cliente2', 'Casa', 'Av 6N # 25-10, Granada', '3.463200', '-76.529000'),
    ('demo_cliente2', 'Trabajo', 'Calle 2 # 9-24, San Antonio', '3.444000', '-76.540100'),
]

# Cada clave aparece en la nota del pedido y permite reconocer el ejemplo
# aunque su estado haya cambiado durante las pruebas.
PEDIDOS_EXTRA = [
    ('A01', 'demo_cliente', 'Centro', 'listo', 'domicilio', 'Casa', 'Perro Especial', 2, 'efectivo', 8),
    ('A02', 'demo_cliente2', 'Norte', 'en_camino', 'domicilio', 'Casa', 'Alitas BBQ', 1, 'tarjeta', 17),
    ('A03', 'demo_cliente2', 'Norte', 'entregado', 'domicilio', 'Casa', 'Hamburguesa Clásica', 1, 'efectivo', 55),
    ('A04', 'demo_cliente', 'Sur', 'recibido', 'domicilio', 'Casa Sur', 'Arepa Mixta', 2, 'transferencia', 12),
    ('A05', 'demo_cliente', 'Sur', 'en_preparacion', 'mostrador', None, 'Tiras de Pollo', 1, 'tarjeta', 20),
    ('A06', 'demo_cliente2', 'San Antonio', 'listo', 'domicilio', 'Trabajo', 'Perro Ranchero', 1, 'efectivo', 24),
    ('A07', 'demo_cliente2', 'San Antonio', 'cancelado', 'mostrador', None, 'Brownie con Helado', 1, 'tarjeta', 39),
    ('A08', 'demo_cliente2', 'Norte', 'entregado', 'mostrador', None, 'Té Frío de Durazno', 2, 'tarjeta', 47),
    ('A09', 'demo_cliente', 'Sur', 'entregado', 'domicilio', 'Casa Sur', 'Hamburguesa Ranchera', 1, 'efectivo', 62),
]
