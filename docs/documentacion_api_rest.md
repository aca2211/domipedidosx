# Documentación de Rutas Web y Endpoints JSON - DomiPedidosX

DomiPedidosX opera bajo una arquitectura híbrida basada en **Django**: renderizado del lado del servidor (SSR) para las vistas principales y **endpoints JSON ligeros** para actualización en tiempo real del estado de pedidos (HU48) y seguimiento GPS del repartidor en vivo (HU37).

---

## 1. Módulo de Usuarios (`users.urls`)

| Método | Ruta | Nombre (`url`) | Descripción | Rol Requerido |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/` | `home` | Página de inicio y selección de sede. | Público |
| `GET` | `/ayuda/` | `manual_usuario` | Manual interactivo del usuario. | Público |
| `GET/POST` | `/registro/` | `register` | Registro de una nueva cuenta de cliente. | Público |
| `GET/POST` | `/login/` | `login` | Inicio de sesión en la plataforma. | Público |
| `POST` | `/logout/` | `logout` | Cierre de sesión seguro. | Autenticado |
| `GET/POST` | `/recuperar/` | `password_reset` | Solicita correo de recuperación de contraseña (HU03). | Público |
| `GET` | `/recuperar/enviado/` | `password_reset_done` | Confirmación de envío de correo de recuperación. | Público |
| `GET/POST` | `/recuperar/<uidb64>/<token>/` | `password_reset_confirm` | Formulario para definir nueva contraseña. | Público |
| `GET` | `/recuperar/completo/` | `password_reset_complete` | Confirmación de cambio de contraseña. | Público |
| `GET/POST` | `/perfil/` | `perfil` | Consulta y edición de datos personales del cliente. | Cliente |
| `GET` | `/direcciones/` | `direccion_lista` | Listado de direcciones guardadas (HU05). | Cliente |
| `GET/POST` | `/direcciones/nueva/` | `direccion_crear` | Registro de una nueva dirección de entrega. | Cliente |
| `GET/POST` | `/direcciones/<int:pk>/editar/` | `direccion_editar` | Edición de una dirección existente. | Cliente |
| `POST` | `/direcciones/<int:pk>/eliminar/` | `direccion_eliminar` | Eliminación de una dirección guardada. | Cliente |
| `POST` | `/direcciones/<int:pk>/principal/` | `direccion_principal` | Marca una dirección como predeterminada. | Cliente |

---

## 2. Módulo de Menú (`menu.urls`)

| Método | Ruta | Nombre (`url`) | Descripción | Rol Requerido |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/menu/?sede=<id>` | `menu_list` | Catálogo de categorías y productos filtrado por sede y disponibilidad. | Público |
| `GET/POST` | `/admin/` | `admin:index` | Panel administrativo Django (sedes, productos, stock, zonas, topes, feriados y promociones). | Operador / Admin |

---

## 3. Módulo de Pedidos - Cliente (`pedidos.urls`)

| Método | Ruta | Nombre (`url`) | Descripción | Rol Requerido |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/pedidos/carrito/` | `carrito_ver` | Resumen del carrito, cálculo de domicilio y promociones aplicables. | Cliente |
| `POST` | `/pedidos/carrito/agregar/` | `carrito_agregar` | Agrega un producto y sus opciones (tamaño/adiciones/exclusiones) al carrito en sesión. | Cliente |
| `POST` | `/pedidos/carrito/actualizar/<str:clave>/` | `carrito_actualizar` | Actualiza la cantidad de una línea del carrito. | Cliente |
| `POST` | `/pedidos/carrito/quitar/<str:clave>/` | `carrito_quitar` | Elimina un ítem del carrito. | Cliente |
| `GET/POST` | `/pedidos/pedido/confirmar/` | `pedido_confirmar` | Checkout: valida cobertura, stock y capacidad, y crea el pedido (HU14). | Cliente |
| `GET` | `/pedidos/mis-pedidos/` | `mis_pedidos` | Historial de pedidos realizados por el cliente. | Cliente |
| `GET` | `/pedidos/pedido/<int:pk>/creado/` | `pedido_creado` | Pantalla de confirmación y seguimiento en vivo del pedido. | Cliente |
| `POST` | `/pedidos/pedido/<int:pk>/cancelar/` | `pedido_cancelar` | Cancela un pedido en estado `recibido` y repone existencias. | Cliente |
| `POST` | `/pedidos/pedido/<int:pk>/repetir/` | `pedido_repetir` | Carga los productos de un pedido anterior en el carrito actual. | Cliente |

---

## 4. Módulo Operativo: Cocina, Operador, Repartidor y Gestión (`pedidos.urls`)

| Método | Ruta | Nombre (`url`) | Descripción | Rol Requerido |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/pedidos/cocina/tablero/` | `cocina_tablero` | Tablero Kanban de cocina filtrado por sede (HU18). | Cocina / Admin |
| `POST` | `/pedidos/cocina/pedido/<int:pk>/avanzar/` | `cocina_avanzar` | Avanza el estado del pedido (`recibido` → `en_preparacion` → `listo`) (HU19). | Cocina / Admin |
| `GET` | `/pedidos/operador/panel/` | `operador_panel` | Panel operativo de sede con alertas de stock, capacidad y pedidos del día (HU21). | Operador / Admin |
| `POST` | `/pedidos/operador/pedido/<int:pk>/asignar/` | `operador_asignar_repartidor` | Asigna manualmente un repartidor disponible y pasa el pedido a `en_camino`. | Operador / Admin |
| `POST` | `/pedidos/operador/pedido/<int:pk>/asignar-auto/` | `operador_asignar_repartidor_auto` | Asigna automáticamente un repartidor disponible al pedido. | Operador / Admin |
| `POST` | `/pedidos/operador/repartidor/<int:pk>/disponibilidad/` | `operador_repartidor_disponibilidad` | Activa o desactiva la disponibilidad de un repartidor para entregas. | Operador / Admin |
| `GET` | `/pedidos/operador/historial/` | `operador_historial` | Historial completo de pedidos de la sede del operador. | Operador / Admin |
| `GET/POST` | `/pedidos/operador/pedido/nuevo/` | `operador_elegir_cliente` | Inicia toma de pedido telefónico/mostrador por operador. | Operador / Admin |
| `GET/POST` | `/pedidos/operador/pedido/armar/` | `operador_armar_pedido` | Construcción de pedido asistido por operador. | Operador / Admin |
| `POST` | `/pedidos/operador/pedido/confirmar/` | `operador_confirmar` | Confirma pedido tomado por el operador. | Operador / Admin |
| `GET` | `/pedidos/repartidor/panel/` | `repartidor_panel` | Panel del repartidor con pedidos `en_camino`, mapa interactivo y controles GPS. | Repartidor / Admin |
| `POST` | `/pedidos/repartidor/pedido/<int:pk>/entregar/` | `repartidor_entregar` | Marca el pedido como `entregado` al finalizar el domicilio. | Repartidor / Admin |
| `GET` | `/pedidos/gestion/pedidos/` | `buscar_pedidos` | Búsqueda global y filtrado avanzado de pedidos. | Operador / Admin |
| `GET` | `/pedidos/gestion/clientes/` | `buscar_clientes` | Directorio y búsqueda de clientes registrados. | Operador / Admin |
| `GET` | `/pedidos/gestion/alertas/` | `admin_alertas` | Consolidado de alertas operativas (retrasos, stock mínimo, capacidad). | Operador / Admin |
| `GET` | `/pedidos/gestion/reportes/` | `admin_reportes_ventas` | Reportes de ventas por sede, método de pago y rango de fechas (HU34). | Operador / Admin |
| `GET` | `/pedidos/gestion/dashboard/` | `admin_dashboard` | Dashboard ejecutivo con indicadores clave de operación. | Admin |

---

## 5. Especificación de Endpoints JSON (Tiempo Real)

### 5.1. Consulta de Estado del Pedido (HU48)
* **Endpoint:** `GET /pedidos/pedido/<int:pk>/estado/`
* **Autenticación:** Sesión activa (Cliente dueño del pedido, Operador o Admin).
* **Descripción:** Devuelve el fragmento HTML actualizado del seguimiento y el estado actual para refrescar la vista sin recargar la página.

### 5.2. Consultar Ubicación del Repartidor en Vivo (HU37)
* **Endpoint:** `GET /pedidos/pedido/<int:pk>/ubicacion/`
* **Autenticación:** Sesión activa (Cliente dueño del pedido, Repartidor asignado, Operador o Admin).
* **Respuesta exitosa (`200 OK`):**
```json
{
  "pedido_id": 15,
  "estado": "en_camino",
  "tiene_ubicacion": true,
  "lat": 3.4516,
  "lng": -76.5320,
  "actualizado_en": "21:15:42"
}