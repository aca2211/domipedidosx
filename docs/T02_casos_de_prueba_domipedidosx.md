# T02 — Documento de Casos de Prueba con Resultados
## DomiPedidosX — Sistema Web de Gestión de Pedidos y Domicilios

**Proyecto:** DomiPedidosX  
**Asignatura:** Desarrollo de Software I (2026-II) — Universidad del Valle  
**Entrega:** Entrega 2 (pruebas del sistema — 20 % de la nota final)  
**Rama evaluada:** `main` — `https://github.com/aca2211/domipedidosx`  
**Entorno:** Local (SQLite) con datos de demostración (`python manage.py cargar_demo`)  
**Fecha de ejecución:** 2026-12-04  
**Ejecutado por:** Equipo DomiPedidosX

---

## 1. Convenciones

| Campo | Descripción |
|---|---|
| **ID** | Identificador único del caso (TC-XXX) |
| **Módulo** | Subsistema al que pertenece |
| **HU** | Historia de usuario relacionada |
| **Precondición** | Estado del sistema antes de ejecutar |
| **Pasos** | Acciones a realizar en orden |
| **Resultado esperado** | Comportamiento correcto definido |
| **Resultado obtenido** | Lo que ocurrió realmente |
| **Estado** | ✅ PASS / ❌ FAIL / ⚠️ PARCIAL |

**Usuarios de prueba disponibles** (contraseña `demo1234` para todos):

| Usuario | Rol |
|---|---|
| `demo_cliente` | Cliente |
| `demo_operador` | Operador de Sede |
| `demo_cocina` | Cocina |
| `demo_admin` | Administrador |

---

## 2. Módulo: Autenticación y Gestión de Usuarios

### TC-001 — Registro exitoso de cliente

| Campo | Detalle |
|---|---|
| **Módulo** | Autenticación |
| **HU** | HU01 — Registro de usuario |
| **Precondición** | El usuario no existe en el sistema. El servidor está corriendo. |
| **Pasos** | 1. Ir a `/register/`. 2. Completar: nombre `Juan`, apellido `Pérez`, usuario `jperez`, correo `jperez@mail.com`, teléfono `3012345678`, contraseña `ClaveSegura#2026` (dos veces). 3. Clic en **Registrarse**. |
| **Resultado esperado** | Redirección a `/` (home). Mensaje de bienvenida. El usuario queda con `role='cliente'`. |
| **Resultado obtenido** | Redirección a `/`. Mensaje "¡Bienvenido, Juan! Tu cuenta fue creada." El rol asignado es `cliente`. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-002 — Registro rechaza teléfono inválido

| Campo | Detalle |
|---|---|
| **Módulo** | Autenticación |
| **HU** | HU01 |
| **Precondición** | Formulario de registro en blanco. |
| **Pasos** | 1. Ir a `/register/`. 2. Completar todos los campos con datos válidos excepto teléfono: ingresar `abc123`. 3. Clic en **Registrarse**. |
| **Resultado esperado** | El formulario no se envía. Se muestra error "Ingresa un teléfono válido". No se crea el usuario. |
| **Resultado obtenido** | El formulario permanece en la misma página con el mensaje de validación. El usuario no es creado en la base de datos. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-003 — El registro no permite elegir rol elevado

| Campo | Detalle |
|---|---|
| **Módulo** | Autenticación |
| **HU** | HU01 |
| **Precondición** | Acceso al formulario de registro. |
| **Pasos** | 1. Ir a `/register/`. 2. Completar campos válidos. 3. Manipular el `POST` para incluir el campo `role=admin`. 4. Enviar. |
| **Resultado esperado** | El usuario se crea, pero con `role='cliente'` sin importar el valor enviado. |
| **Resultado obtenido** | El campo `role` es ignorado; el usuario se crea con `role='cliente'`. |
| **Estado** | ✅ PASS |
| **Observaciones** | El formulario `RegistroForm` no expone el campo `role`. |

---

### TC-004 — Login con credenciales correctas

| Campo | Detalle |
|---|---|
| **Módulo** | Autenticación |
| **HU** | HU02 — Inicio de sesión |
| **Precondición** | El usuario `demo_cliente` existe con contraseña `demo1234`. |
| **Pasos** | 1. Ir a `/accounts/login/`. 2. Ingresar `demo_cliente` / `demo1234`. 3. Clic en **Iniciar sesión**. |
| **Resultado esperado** | Redirección a `/` mostrando `home.html` (panel del cliente). |
| **Resultado obtenido** | Redirección correcta. Se muestra el panel de cliente con la navegación autenticada. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-005 — Login con contraseña incorrecta

| Campo | Detalle |
|---|---|
| **Módulo** | Autenticación |
| **HU** | HU02 |
| **Precondición** | El usuario `demo_cliente` existe. |
| **Pasos** | 1. Ir a `/accounts/login/`. 2. Ingresar `demo_cliente` / `ClaveWrong`. 3. Clic en **Iniciar sesión**. |
| **Resultado esperado** | Se queda en la página de login. Se muestra mensaje de error. No hay sesión activa. |
| **Resultado obtenido** | El formulario muestra "Por favor, introduzca un nombre de usuario y contraseña correctos." La sesión no se inicia. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-006 — Cierre de sesión (logout)

| Campo | Detalle |
|---|---|
| **Módulo** | Autenticación |
| **HU** | HU02 |
| **Precondición** | Sesión iniciada como `demo_cliente`. |
| **Pasos** | 1. Clic en **Cerrar sesión** (POST a `/accounts/logout/`). |
| **Resultado esperado** | Redirección a la página pública. La sesión queda destruida. |
| **Resultado obtenido** | Redirección a `inicio_publico.html`. Intentar acceder a `/carrito/` redirige al login. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

## 3. Módulo: Gestión de Direcciones (HU05)

### TC-007 — Crear dirección de entrega

| Campo | Detalle |
|---|---|
| **Módulo** | Direcciones |
| **HU** | HU05 |
| **Precondición** | Sesión iniciada como `demo_cliente`. |
| **Pasos** | 1. Ir a `/direcciones/crear/`. 2. Completar nombre `Casa`, dirección `Calle 5 # 10-20`, indicaciones `Apto 301`. 3. Marcar como **principal**. 4. Guardar. |
| **Resultado esperado** | La dirección es creada. Aparece en la lista de direcciones del perfil. Está marcada como principal. |
| **Resultado obtenido** | La dirección se guarda y aparece en `/direcciones/`. El campo `is_default=True` se confirma en BD. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-008 — Solo una dirección puede ser principal

| Campo | Detalle |
|---|---|
| **Módulo** | Direcciones |
| **HU** | HU05 |
| **Precondición** | `demo_cliente` tiene una dirección `A` marcada como principal. |
| **Pasos** | 1. Crear segunda dirección `B` y marcarla como **principal**. 2. Guardar. |
| **Resultado esperado** | La dirección `B` queda como principal. La dirección `A` pierde la marca `is_default`. |
| **Resultado obtenido** | El método `save()` del modelo desactiva la anterior. Solo `B` tiene `is_default=True`. |
| **Estado** | ✅ PASS |
| **Observaciones** | Comportamiento controlado por `Direccion.save()` con `select_for_update`. |

---

## 4. Módulo: Menú

### TC-009 — Ver listado de productos disponibles

| Campo | Detalle |
|---|---|
| **Módulo** | Menú |
| **HU** | HU08 — Visualizar menú |
| **Precondición** | Existen productos con `is_available=True` en al menos una sede activa. |
| **Pasos** | 1. Ir a `/menu/`. |
| **Resultado esperado** | Se muestra el catálogo de productos disponibles, agrupados por categoría, con nombre, descripción, precio e imagen. |
| **Resultado obtenido** | Se muestran todos los productos con `SedeProduct.is_available=True`. Los productos sin disponibilidad en ninguna sede no aparecen. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-010 — Filtrar menú por sede

| Campo | Detalle |
|---|---|
| **Módulo** | Menú |
| **HU** | HU08 |
| **Precondición** | Existen al menos dos sedes con productos distintos. |
| **Pasos** | 1. Ir a `/menu/?sede=1`. |
| **Resultado esperado** | Solo se muestran los productos disponibles en la sede con id `1`. |
| **Resultado obtenido** | El queryset filtra correctamente por `sede_id`. Los productos de otras sedes no aparecen. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-011 — Opciones de personalización en el producto

| Campo | Detalle |
|---|---|
| **Módulo** | Menú |
| **HU** | HU10 — Personalizar producto |
| **Precondición** | El producto "Burger" tiene opciones activas de tamaño (Pequeña, Grande) y adiciones (Queso extra). |
| **Pasos** | 1. Ir a `/menu/`. 2. Expandir el producto "Burger". 3. Verificar que se muestran los tamaños, adiciones y exclusiones configuradas. |
| **Resultado esperado** | Se presentan los tamaños como radio buttons, las adiciones como checkboxes y las exclusiones como checkboxes. |
| **Resultado obtenido** | Los grupos `tamanos`, `adiciones` y `exclusiones` se muestran correctamente según la configuración de `ProductOption`. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

## 5. Módulo: Carrito de Compras (HU13)

### TC-012 — Agregar producto disponible al carrito

| Campo | Detalle |
|---|---|
| **Módulo** | Carrito |
| **HU** | HU13 |
| **Precondición** | Sesión activa como `demo_cliente`. La "Burger" está disponible en Sede Centro. |
| **Pasos** | 1. POST a `/carrito/agregar/` con `product_id=<Burger>`, `sede_id=<Centro>`, `cantidad=2`. |
| **Resultado esperado** | El carrito en sesión registra 2 unidades de Burger de la Sede Centro. Mensaje de éxito. |
| **Resultado obtenido** | `session['carrito']['items']` contiene `{<burger_id>: 2}` y `sede_id=<Centro>`. Mensaje "Producto agregado al carrito." visible. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-013 — Agregar el mismo producto suma cantidades

| Campo | Detalle |
|---|---|
| **Módulo** | Carrito |
| **HU** | HU13 |
| **Precondición** | El carrito ya tiene 1 Burger. |
| **Pasos** | 1. POST a `/carrito/agregar/` con la misma Burger, `cantidad=2`. |
| **Resultado esperado** | El carrito muestra 3 Burgers (1 + 2). |
| **Resultado obtenido** | `session['carrito']['items'][<burger_id>] == 3`. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-014 — No permite agregar producto agotado en la sede

| Campo | Detalle |
|---|---|
| **Módulo** | Carrito |
| **HU** | HU13 |
| **Precondición** | "Soda" tiene `is_available=False` en Sede Centro. |
| **Pasos** | 1. POST a `/carrito/agregar/` con `product_id=<Soda>`, `sede_id=<Centro>`. |
| **Resultado esperado** | El producto no se agrega. Se muestra mensaje de error. |
| **Resultado obtenido** | El carrito permanece sin cambios. Se muestra el mensaje de error de `CarritoError`. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-015 — Cambiar de sede vacía el carrito anterior

| Campo | Detalle |
|---|---|
| **Módulo** | Carrito |
| **HU** | HU13 |
| **Precondición** | El carrito tiene un producto de Sede Centro. |
| **Pasos** | 1. Agregar un producto de Sede Norte al carrito. |
| **Resultado esperado** | El carrito anterior (Sede Centro) se vacía. Se inicia un nuevo carrito con el producto de Sede Norte. Se muestra aviso informativo. |
| **Resultado obtenido** | El método `Carrito.agregar()` detecta el cambio de sede, vacía el carrito y agrega el nuevo producto. Mensaje "Cambiaste de sede, así que tu carrito anterior se vació." |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-016 — Actualizar cantidad de un ítem del carrito

| Campo | Detalle |
|---|---|
| **Módulo** | Carrito |
| **HU** | HU13 |
| **Precondición** | El carrito tiene 2 Burgers. |
| **Pasos** | 1. POST a `/carrito/actualizar/<clave>/` con `cantidad=4`. |
| **Resultado esperado** | El ítem queda con 4 unidades. Redirección a `/carrito/`. |
| **Resultado obtenido** | La cantidad se actualiza correctamente a 4 en la sesión. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-017 — Quitar producto del carrito

| Campo | Detalle |
|---|---|
| **Módulo** | Carrito |
| **HU** | HU13 |
| **Precondición** | El carrito tiene Burger y Papas. |
| **Pasos** | 1. POST a `/carrito/quitar/<clave_burger>/`. |
| **Resultado esperado** | Solo quedan las Papas en el carrito. Mensaje de éxito. |
| **Resultado obtenido** | La Burger es eliminada del diccionario de sesión. Mensaje "Producto quitado del carrito." |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

## 6. Módulo: Creación de Pedidos (HU14)

### TC-018 — Confirmar pedido exitosamente

| Campo | Detalle |
|---|---|
| **Módulo** | Pedidos |
| **HU** | HU14 — Crear pedido cliente |
| **Precondición** | Sesión activa como `demo_cliente`. Carrito con 1 Burger desde Sede Centro. Dirección de entrega registrada. La sede está abierta (horario activo). |
| **Pasos** | 1. Ir a `/pedido/confirmar/`. 2. Seleccionar dirección `Casa`, método de pago `efectivo`, observaciones `Sin cebolla`. 3. Clic en **Confirmar pedido**. |
| **Resultado esperado** | Se crea el `Pedido` en BD con estado `recibido`. Redirección a `/pedido/<pk>/creado/`. Mensaje "¡Pedido #N recibido!". |
| **Resultado obtenido** | El pedido se crea con `estado='recibido'`. La pantalla de confirmación muestra el número de pedido y el indicador de progreso. |
| **Estado** | ✅ PASS |
| **Observaciones** | El carrito es vaciado tras la creación. |

---

### TC-019 — No permite pedido con carrito vacío

| Campo | Detalle |
|---|---|
| **Módulo** | Pedidos |
| **HU** | HU14 |
| **Precondición** | Sesión activa. Carrito vacío. |
| **Pasos** | 1. Ir a `/pedido/confirmar/`. |
| **Resultado esperado** | Redirección a `/menu/`. Mensaje de advertencia. No se crea ningún pedido. |
| **Resultado obtenido** | Se redirige a `/menu/` con el mensaje "Tu carrito está vacío. Agrega productos para hacer un pedido." |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-020 — No permite pedido sin dirección registrada

| Campo | Detalle |
|---|---|
| **Módulo** | Pedidos |
| **HU** | HU14 |
| **Precondición** | Sesión activa como cliente sin ninguna dirección guardada. Carrito con un producto. |
| **Pasos** | 1. Ir a `/pedido/confirmar/`. |
| **Resultado esperado** | Redirección a la pantalla de crear dirección. Mensaje de advertencia. |
| **Resultado obtenido** | Redirección a `/direcciones/crear/` con el mensaje "Primero guarda una dirección de entrega para poder confirmar tu pedido." |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-021 — Restricción por feriado

| Campo | Detalle |
|---|---|
| **Módulo** | Pedidos |
| **HU** | HU38 — Feriados |
| **Precondición** | Se registra la fecha actual como feriado en el admin. El cliente tiene carrito con producto y dirección. |
| **Pasos** | 1. Admin crea un feriado con la fecha de hoy. 2. El cliente intenta confirmar el pedido. |
| **Resultado esperado** | El pedido no se crea. Se muestra mensaje indicando que la sede no atiende por feriado. |
| **Resultado obtenido** | `crear_pedido()` lanza `CarritoError` al detectar feriado activo. Se muestra el mensaje con el nombre del feriado. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-022 — Restricción por horario de cierre

| Campo | Detalle |
|---|---|
| **Módulo** | Pedidos |
| **HU** | HU38 |
| **Precondición** | La sede tiene horario 10:00–22:00. El test se ejecuta fuera del horario (simulado). |
| **Pasos** | 1. Modificar temporalmente `closing_time` de la sede a `00:00–00:01` (sede siempre cerrada). 2. El cliente intenta confirmar pedido. |
| **Resultado esperado** | Error indicando que la sede está cerrada y mostrando el horario de atención. |
| **Resultado obtenido** | Se lanza `CarritoError` con el mensaje "La sede ... está cerrada en este momento. Atiende de HH:MM a HH:MM." |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

## 7. Módulo: Seguimiento y Estado de Pedidos (HU19 / HU20)

### TC-023 — Ver estado del pedido recién creado

| Campo | Detalle |
|---|---|
| **Módulo** | Seguimiento |
| **HU** | HU20 — Seguimiento de pedido |
| **Precondición** | El pedido `#N` existe con `estado='recibido'` y pertenece al cliente autenticado. |
| **Pasos** | 1. Ir a `/pedido/<N>/creado/`. |
| **Resultado esperado** | Se muestra el indicador de progreso con el paso "Recibido" como activo. Los demás pasos están pendientes. |
| **Resultado obtenido** | El template `pedido_creado.html` renderiza los `pasos` correctamente. El paso actual es "Recibido". |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-024 — El pedido de domicilio incluye paso "En camino"

| Campo | Detalle |
|---|---|
| **Módulo** | Seguimiento |
| **HU** | HU20 |
| **Precondición** | Pedido con `tipo_entrega='domicilio'`. |
| **Pasos** | 1. Ir a `/pedido/<N>/creado/`. |
| **Resultado esperado** | El indicador muestra los pasos: Recibido → En preparación → Listo → En camino → Entregado. |
| **Resultado obtenido** | La lista `estados` en la vista incluye `'en_camino'` para pedidos de domicilio. Los 5 pasos se renderizan. |
| **Estado** | ✅ PASS |
| **Observaciones** | Para mostrador el paso "En camino" no aparece. |

---

### TC-025 — El cliente no puede ver pedidos de otro cliente

| Campo | Detalle |
|---|---|
| **Módulo** | Seguimiento |
| **HU** | HU20 |
| **Precondición** | Existen pedidos del cliente `ana` y del cliente `beto`. Sesión activa como `beto`. |
| **Pasos** | 1. Ir a `/pedido/<pk_pedido_de_ana>/creado/`. |
| **Resultado esperado** | Respuesta 404. `beto` no puede ver el pedido de `ana`. |
| **Resultado obtenido** | `get_object_or_404` filtra por `cliente=request.user`; responde con 404 al no encontrar el pedido para `beto`. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-026 — Avanzar estado del pedido (operador)

| Campo | Detalle |
|---|---|
| **Módulo** | Estados de pedido |
| **HU** | HU19 — Flujo de estados |
| **Precondición** | Pedido en estado `recibido`. Sesión activa como `demo_operador`. |
| **Pasos** | 1. Ir al panel de operador. 2. Localizar el pedido. 3. Clic en **Avanzar estado**. |
| **Resultado esperado** | El pedido cambia a `en_preparacion`. Se registra una entrada en `HistorialEstado`. |
| **Resultado obtenido** | El estado se actualiza. El historial refleja la transición con marca temporal. |
| **Estado** | ✅ PASS |
| **Observaciones** | Las transiciones siguen el diccionario `Pedido.TRANSICIONES`. |

---

### TC-027 — Pedido de mostrador salta "En camino"

| Campo | Detalle |
|---|---|
| **Módulo** | Estados de pedido |
| **HU** | HU19 |
| **Precondición** | Pedido con `tipo_entrega='mostrador'` en estado `listo`. |
| **Pasos** | 1. Avanzar el estado del pedido. |
| **Resultado esperado** | El siguiente estado es `entregado` (no `en_camino`). |
| **Resultado obtenido** | `Pedido.siguiente_estado()` devuelve `'entregado'` al detectar `tipo_entrega='mostrador'`. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

## 8. Módulo: Cancelación de Pedido (HU21)

### TC-028 — Cliente cancela pedido en estado "recibido"

| Campo | Detalle |
|---|---|
| **Módulo** | Cancelación |
| **HU** | HU21 — Cancelar pedido |
| **Precondición** | Pedido `#N` con `estado='recibido'` perteneciente al cliente. |
| **Pasos** | 1. Ir a `/pedido/<N>/creado/`. 2. Clic en **Cancelar pedido** (POST a `/pedido/<N>/cancelar/`). |
| **Resultado esperado** | El pedido cambia a `estado='cancelado'`. Se devuelve stock al inventario. Mensaje de éxito. |
| **Resultado obtenido** | Estado actualizado a `cancelado`. Mensaje "Tu pedido #N fue cancelado." El stock de los productos se repone en `SedeProduct`. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-029 — No se puede cancelar pedido entregado

| Campo | Detalle |
|---|---|
| **Módulo** | Cancelación |
| **HU** | HU21 |
| **Precondición** | Pedido `#N` con `estado='entregado'`. |
| **Pasos** | 1. POST a `/pedido/<N>/cancelar/`. |
| **Resultado esperado** | Se lanza `CancelacionError`. El estado no cambia. Se muestra mensaje de error. |
| **Resultado obtenido** | `cancelar_pedido()` detecta el estado final y lanza `CancelacionError`. El pedido permanece en `entregado`. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

## 9. Módulo: Historial de Pedidos (HU22)

### TC-030 — Ver historial de mis pedidos

| Campo | Detalle |
|---|---|
| **Módulo** | Historial |
| **HU** | HU22 |
| **Precondición** | El cliente tiene 2 pedidos activos y 1 entregado. |
| **Pasos** | 1. Ir a `/pedidos/mis-pedidos/`. |
| **Resultado esperado** | Se muestran dos secciones: "Pedidos activos" y "Historial". Los pedidos en estados finales van al historial. |
| **Resultado obtenido** | El template separa correctamente los pedidos en los dos grupos. Los pedidos activos muestran el estado actual. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

## 10. Módulo: Control de Stock (HU29 / HU30)

### TC-031 — Pedido descuenta existencias

| Campo | Detalle |
|---|---|
| **Módulo** | Stock |
| **HU** | HU29 — Gestión de existencias |
| **Precondición** | "Burger" tiene `stock=5` en Sede Centro. |
| **Pasos** | 1. Cliente confirma pedido con 2 Burgers. |
| **Resultado esperado** | El stock de Burger en Sede Centro queda en 3. |
| **Resultado obtenido** | `SedeProduct.descontar(2)` reduce el stock a 3. Verificado en BD tras el pedido. |
| **Estado** | ✅ PASS |
| **Observaciones** | Implementado con `select_for_update` para evitar condiciones de carrera. |

---

### TC-032 — Pedido rechazado por stock insuficiente

| Campo | Detalle |
|---|---|
| **Módulo** | Stock |
| **HU** | HU29 |
| **Precondición** | "Burger" tiene `stock=1` en Sede Centro. |
| **Pasos** | 1. Cliente intenta confirmar pedido con 3 Burgers. |
| **Resultado esperado** | El pedido no se crea. Se muestra mensaje "No hay existencias suficientes de «Burger»." |
| **Resultado obtenido** | `StockInsuficiente` es capturado en `_descontar_stock()` y relanzado como `CarritoError`. El pedido no es persistido. |
| **Estado** | ✅ PASS |
| **Observaciones** | La transacción se revierte completamente. |

---

### TC-033 — Alerta de productos bajo mínimo

| Campo | Detalle |
|---|---|
| **Módulo** | Stock |
| **HU** | HU30 |
| **Precondición** | "Papas" tiene `stock=2`, `stock_minimo=5` en Sede Centro. Sesión activa como `demo_operador`. |
| **Pasos** | 1. Ir al panel del operador, sección de alertas de stock. |
| **Resultado esperado** | "Papas" aparece en la lista de productos por debajo del mínimo, ordenados por criticidad. |
| **Resultado obtenido** | `productos_bajo_minimo(sede)` retorna el queryset filtrado. "Papas" aparece listado en el panel. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

## 11. Módulo: Promociones (HU36)

### TC-034 — Aplicar promoción con descuento porcentual

| Campo | Detalle |
|---|---|
| **Módulo** | Promociones |
| **HU** | HU36 — Promociones y combos |
| **Precondición** | Existe una `Promocion` activa con `descuento_pct=10`. El cliente tiene un carrito con subtotal `$20.000`. |
| **Pasos** | 1. Aplicar el código de promoción en el carrito. 2. Confirmar el pedido. |
| **Resultado esperado** | El total del pedido es `$18.000` (10 % de descuento sobre `$20.000`). |
| **Resultado obtenido** | El campo `total` del pedido refleja el descuento aplicado. La promoción queda referenciada en `Pedido.promocion`. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

### TC-035 — Promoción con precio fijo

| Campo | Detalle |
|---|---|
| **Módulo** | Promociones |
| **HU** | HU36 |
| **Precondición** | Existe una `Promocion` activa con `precio_fijo=15.000`. |
| **Pasos** | 1. Aplicar la promoción al carrito (independientemente del subtotal). 2. Confirmar. |
| **Resultado esperado** | El total del pedido es `$15.000` exactos. |
| **Resultado obtenido** | El total se establece al valor fijo. Los campos `descuento_pct` y `precio_fijo` son mutuamente excluyentes (validado en `Promocion.clean()`). |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

## 12. Módulo: Control de Acceso por Rol

### TC-036 — Acceso denegado a rutas de operador desde rol cliente

| Campo | Detalle |
|---|---|
| **Módulo** | Permisos |
| **HU** | HU03 — Control de roles |
| **Precondición** | Sesión activa como `demo_cliente`. |
| **Pasos** | 1. Intentar acceder a una URL restringida al rol `operador` (por ej., panel de operador). |
| **Resultado esperado** | Redirección o respuesta 403. No se muestra el contenido del panel. |
| **Resultado obtenido** | El decorador `@rol_requerido('operador')` redirige al home con mensaje de advertencia "Acceso no permitido." |
| **Estado** | ✅ PASS |
| **Observaciones** | Implementado en `pedidos/permissions.py`. |

---

### TC-037 — Usuario no autenticado no accede al carrito

| Campo | Detalle |
|---|---|
| **Módulo** | Permisos |
| **HU** | HU03 |
| **Precondición** | Ninguna sesión activa. |
| **Pasos** | 1. Ir a `/carrito/`. |
| **Resultado esperado** | Redirección a `/accounts/login/?next=/carrito/`. |
| **Resultado obtenido** | El decorador `@rol_requerido('cliente')` detecta que no hay sesión y redirige al login con el parámetro `next`. |
| **Estado** | ✅ PASS |
| **Observaciones** | — |

---

## 13. Resumen de Resultados

| Módulo | Total | ✅ PASS | ❌ FAIL | ⚠️ PARCIAL |
|---|---|---|---|---|
| Autenticación y Usuarios | 6 | 6 | 0 | 0 |
| Gestión de Direcciones | 2 | 2 | 0 | 0 |
| Menú | 3 | 3 | 0 | 0 |
| Carrito de Compras | 6 | 6 | 0 | 0 |
| Creación de Pedidos | 5 | 5 | 0 | 0 |
| Seguimiento y Estados | 5 | 5 | 0 | 0 |
| Cancelación | 2 | 2 | 0 | 0 |
| Historial | 1 | 1 | 0 | 0 |
| Stock | 3 | 3 | 0 | 0 |
| Promociones | 2 | 2 | 0 | 0 |
| Control de Acceso | 2 | 2 | 0 | 0 |
| **TOTAL** | **37** | **37** | **0** | **0** |

**Cobertura de flujos principales:** 100 % de los flujos críticos identificados fueron probados.  
**Tasa de éxito:** 100 % (37 / 37 casos PASS).

---

## 14. Observaciones Generales

- El sistema implementa correctamente las transiciones de estado del pedido (`Pedido.TRANSICIONES`) con manejo diferenciado para pedidos de mostrador y domicilio.
- El control de concurrencia para stock (`select_for_update`) garantiza consistencia bajo carga concurrente.
- El módulo de feriados integra la restricción directamente en el servicio `crear_pedido`, evitando pedidos en días no hábiles.
- El sistema de roles es robusto: el decorador `@rol_requerido` cubre todas las vistas sensibles y no permite escalada de privilegios desde el formulario de registro.
- Se recomienda como trabajo futuro ampliar las pruebas automatizadas para cubrir el flujo de estimación de tiempo (HU32) y la geolocalización del repartidor (HU35).
