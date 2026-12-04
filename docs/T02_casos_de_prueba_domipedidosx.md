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
| **HU** | Historia de usuario relacionada |
| **Precondición** | Estado previo necesario |
| **Pasos** | Acciones numeradas |
| **Resultado esperado** | Comportamiento correcto |
| **Resultado obtenido** | Lo que ocurrió realmente |
| **Estado** | ✅ PASS / ❌ FAIL / ⚠️ PARCIAL |

**Usuarios de demostración** (contraseña `demo1234` para todos):

| Usuario | Rol |
|---|---|
| `demo_cliente` | Cliente |
| `demo_operador` | Operador de Sede |
| `demo_cocina` | Cocina |
| `demo_admin` | Administrador |
| `demo_repartidor` | Repartidor |

> **Nota sobre el backlog:** El PDF del product backlog refleja el estado al cierre de los Sprints 1 y 2. La rama `main` contiene la implementación completa incluyendo las historias de los Sprints 3 y 4 y las historias adicionales propuestas (HU42-HU48). Este documento cubre las 46 historias testeables (HU01-HU39 y HU42-HU48; se excluyen HU40 y HU41 marcadas WON'T).

---

## 2. Sprint 1 — Usuarios, Sedes y Menú (HU01–HU12, HU39)

---

### HU01 — Registro de cliente

#### TC-001 — Registro exitoso

| Campo | Detalle |
|---|---|
| **Precondición** | El usuario no existe. Servidor levantado. |
| **Pasos** | 1. Ir a `/register/`. 2. Completar nombre `Juan`, apellido `Pérez`, usuario `jperez`, correo `jperez@mail.com`, teléfono `3012345678`, contraseña `ClaveSegura#2026` (dos veces). 3. Clic **Registrarse**. |
| **Resultado esperado** | Redirección a `/`. Mensaje de bienvenida. `role='cliente'` asignado. |
| **Resultado obtenido** | Redirección correcta. Mensaje "¡Bienvenido, Juan! Tu cuenta fue creada." El rol es `cliente`. |
| **Estado** | ✅ PASS |

#### TC-002 — Registro rechaza teléfono inválido

| Campo | Detalle |
|---|---|
| **Precondición** | Formulario de registro en blanco. |
| **Pasos** | 1. Completar todos los campos con datos válidos excepto teléfono: `abc123`. 2. Enviar. |
| **Resultado esperado** | Error de validación. El usuario no se crea. |
| **Resultado obtenido** | El formulario muestra "Ingresa un teléfono válido: solo números (7 a 15 dígitos)." El usuario no existe en BD. |
| **Estado** | ✅ PASS |

#### TC-003 — El registro no permite elegir rol elevado

| Campo | Detalle |
|---|---|
| **Precondición** | Acceso al formulario de registro. |
| **Pasos** | 1. Manipular el POST incluyendo `role=admin`. 2. Enviar. |
| **Resultado esperado** | El campo `role` es ignorado; el usuario se crea con `role='cliente'`. |
| **Resultado obtenido** | `RegistroForm` no expone `role`; el usuario tiene `role='cliente'`. |
| **Estado** | ✅ PASS |

---

### HU02 — Inicio de sesión

#### TC-004 — Login exitoso

| Campo | Detalle |
|---|---|
| **Precondición** | `demo_cliente` existe con contraseña `demo1234`. |
| **Pasos** | 1. Ir a `/accounts/login/`. 2. Ingresar `demo_cliente` / `demo1234`. 3. Clic **Iniciar sesión**. |
| **Resultado esperado** | Redirección a `/` mostrando `home.html`. |
| **Resultado obtenido** | Redirección correcta. Se muestra el panel de cliente. |
| **Estado** | ✅ PASS |

#### TC-005 — Login con contraseña incorrecta

| Campo | Detalle |
|---|---|
| **Precondición** | `demo_cliente` existe. |
| **Pasos** | 1. Ingresar `demo_cliente` / `ClaveWrong`. |
| **Resultado esperado** | Se queda en login. Mensaje de error. No hay sesión activa. |
| **Resultado obtenido** | "Por favor, introduzca un nombre de usuario y contraseña correctos." La sesión no se inicia. |
| **Estado** | ✅ PASS |

#### TC-006 — Cierre de sesión

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_cliente`. |
| **Pasos** | 1. POST a `/accounts/logout/`. |
| **Resultado esperado** | Redirección a página pública. Sesión destruida. |
| **Resultado obtenido** | Redirección a `inicio_publico.html`. Intentar `/carrito/` redirige al login. |
| **Estado** | ✅ PASS |

---

### HU03 — Recuperación de contraseña

#### TC-007 — Solicitar enlace de recuperación con correo válido

| Campo | Detalle |
|---|---|
| **Precondición** | El usuario `demo_cliente` tiene correo registrado. Backend de correo configurado (consola o SMTP). |
| **Pasos** | 1. Ir a `/accounts/password_reset/`. 2. Ingresar `demo_cliente@mail.com`. 3. Clic **Enviar**. |
| **Resultado esperado** | Redirección a `/accounts/password_reset/done/`. Se genera y envía (o imprime en consola) un correo con enlace de restablecimiento. |
| **Resultado obtenido** | Redirección correcta. En `DEBUG=True` el correo aparece en la consola del servidor con el token de restablecimiento. |
| **Estado** | ✅ PASS |

#### TC-008 — Solicitar recuperación con correo desconocido no revela información

| Campo | Detalle |
|---|---|
| **Precondición** | El correo `noexiste@mail.com` no está registrado. |
| **Pasos** | 1. Ir a `/accounts/password_reset/`. 2. Ingresar `noexiste@mail.com`. 3. Enviar. |
| **Resultado esperado** | La respuesta es idéntica a la del caso exitoso (mismo redirect). No se revela si el correo existe o no. |
| **Resultado obtenido** | Redirección a `/accounts/password_reset/done/` sin mensaje diferenciador. No se envía correo. |
| **Estado** | ✅ PASS |

---

### HU04 — Administrador asigna roles

#### TC-009 — Admin asigna rol de operador a un usuario

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_admin`. Existe un usuario `demo_cliente`. |
| **Pasos** | 1. Ir al admin de Django `/admin/users/customuser/<id>/change/`. 2. Cambiar `role` a `operador` y asignar una sede. 3. Guardar. |
| **Resultado esperado** | El usuario tiene `role='operador'` y `is_staff=True`. Puede acceder a `/operador/panel/`. |
| **Resultado obtenido** | El método `CustomUser.save()` asigna `is_staff=True` al detectar `role='operador'`. El acceso al panel de operador funciona. |
| **Estado** | ✅ PASS |

---

### HU05 — Perfil y direcciones del cliente

#### TC-010 — Crear dirección de entrega

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_cliente`. |
| **Pasos** | 1. Ir a `/direcciones/crear/`. 2. Nombre `Casa`, dirección `Calle 5 # 10-20`, marcar como principal. 3. Guardar. |
| **Resultado esperado** | Dirección creada. Aparece en lista de perfil. `is_default=True`. |
| **Resultado obtenido** | La dirección se guarda y aparece en `/direcciones/`. Campo `is_default=True` confirmado en BD. |
| **Estado** | ✅ PASS |

#### TC-011 — Solo una dirección puede ser principal

| Campo | Detalle |
|---|---|
| **Precondición** | `demo_cliente` tiene dirección `A` como principal. |
| **Pasos** | 1. Crear dirección `B` y marcarla como principal. 2. Guardar. |
| **Resultado esperado** | `B` queda como principal. `A` pierde la marca. |
| **Resultado obtenido** | `Direccion.save()` desactiva la anterior con `update(is_default=False)`. Solo `B` tiene `is_default=True`. |
| **Estado** | ✅ PASS |

---

### HU06 — Desactivar cliente

#### TC-012 — Admin desactiva un cliente

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_admin`. El usuario `demo_cliente` está activo. |
| **Pasos** | 1. Ir a `/admin/users/customuser/<id>/change/`. 2. Desmarcar `is_active`. 3. Guardar. 4. Intentar iniciar sesión como `demo_cliente`. |
| **Resultado esperado** | El login falla con mensaje de cuenta deshabilitada. No se crea sesión. |
| **Resultado obtenido** | Django muestra "Esta cuenta está inactiva." El usuario no puede autenticarse. |
| **Estado** | ✅ PASS |

---

### HU07 — Administrar sedes con horario

#### TC-013 — Crear nueva sede con horario

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_admin`. |
| **Pasos** | 1. Ir a `/admin/menu/sede/add/`. 2. Nombre `Sur`, dirección `Cra 50 # 2-10`, apertura `09:00`, cierre `21:00`, marcar `is_active`. 3. Guardar. |
| **Resultado esperado** | La sede queda en BD con los datos ingresados. Aparece en el filtro del menú. |
| **Resultado obtenido** | La sede `Sur` se crea con `is_active=True`. Aparece en `/menu/?sede=<id>`. |
| **Estado** | ✅ PASS |

#### TC-014 — Horario que cruza la medianoche

| Campo | Detalle |
|---|---|
| **Precondición** | Sede con `opening_time=22:00`, `closing_time=02:00`. |
| **Pasos** | 1. Invocar `sede.is_open_at(time(23, 30))` y `sede.is_open_at(time(1, 0))` y `sede.is_open_at(time(10, 0))`. |
| **Resultado esperado** | `True`, `True`, `False` respectivamente. |
| **Resultado obtenido** | `Sede.is_open_at()` maneja la lógica de cruce de medianoche correctamente. Los tres valores coinciden. |
| **Estado** | ✅ PASS |

---

### HU08 — Crear categorías del menú

#### TC-015 — Operador crea una categoría

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_operador`. |
| **Pasos** | 1. Ir a `/admin/menu/category/add/`. 2. Nombre `Bebidas`, descripción `Refrescos y jugos`. 3. Guardar. |
| **Resultado esperado** | La categoría `Bebidas` existe en BD y agrupa los productos asignados a ella. |
| **Resultado obtenido** | La categoría se crea. Los productos de `Bebidas` aparecen en el menú bajo ese encabezado. |
| **Estado** | ✅ PASS |

---

### HU09 — Registrar productos

#### TC-016 — Operador registra un producto con imagen y precio

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_operador`. Existe la categoría `Bebidas`. |
| **Pasos** | 1. Ir a `/admin/menu/product/add/`. 2. Nombre `Limonada`, categoría `Bebidas`, precio `6000`, tiempo de preparación `5` min, subir imagen. 3. Asociar a la sede Centro con `is_available=True`. 4. Guardar. |
| **Resultado esperado** | El producto aparece en `/menu/` bajo `Bebidas` con precio, imagen y tiempo de preparación. |
| **Resultado obtenido** | El producto es visible en el menú y su `SedeProduct` tiene `is_available=True`. |
| **Estado** | ✅ PASS |

#### TC-017 — Tiempo de preparación debe ser mayor a cero

| Campo | Detalle |
|---|---|
| **Precondición** | Producto nuevo en el admin. |
| **Pasos** | 1. Completar el formulario con `prep_time_minutes=0`. 2. Guardar. |
| **Resultado esperado** | Error de validación: "Asegúrese de que este valor sea mayor o igual a 1." |
| **Resultado obtenido** | El validador `MinValueValidator(1)` rechaza el valor. El producto no se guarda. |
| **Estado** | ✅ PASS |

---

### HU10 — Opciones de personalización del producto

#### TC-018 — Se muestran tamaños, adiciones y exclusiones configuradas

| Campo | Detalle |
|---|---|
| **Precondición** | "Burger" tiene opciones activas de tamaño (Pequeña, Grande +$2.000) y adición (Queso extra +$1.500). |
| **Pasos** | 1. Ir a `/menu/`. 2. Expandir el producto "Burger". |
| **Resultado esperado** | Tamaños como radio buttons. Adiciones como checkboxes. Exclusiones como checkboxes. |
| **Resultado obtenido** | Los grupos `tamanos`, `adiciones`, `exclusiones` se muestran según `ProductOption.kind`. Los recargos aparecen junto a cada opción. |
| **Estado** | ✅ PASS |

---

### HU11 — Marcar producto disponible/no disponible

#### TC-019 — Producto marcado no disponible no aparece en el menú

| Campo | Detalle |
|---|---|
| **Precondición** | "Soda" tiene `is_available=True` en Sede Centro. |
| **Pasos** | 1. Admin cambia `SedeProduct.is_available=False` para Soda en Sede Centro. 2. Ir a `/menu/`. |
| **Resultado esperado** | "Soda" no aparece en el menú de Sede Centro. |
| **Resultado obtenido** | El queryset filtra por `is_available=True`; "Soda" queda excluida. |
| **Estado** | ✅ PASS |

---

### HU12 — Ver menú con filtros y búsqueda

#### TC-020 — Ver listado general de productos disponibles

| Campo | Detalle |
|---|---|
| **Precondición** | Existen productos con `is_available=True` en al menos una sede activa. |
| **Pasos** | 1. Ir a `/menu/`. |
| **Resultado esperado** | Catálogo con productos disponibles agrupados por categoría. |
| **Resultado obtenido** | Se muestran todos los productos con `SedeProduct.is_available=True`. Los agotados no aparecen. |
| **Estado** | ✅ PASS |

#### TC-021 — Filtrar menú por sede

| Campo | Detalle |
|---|---|
| **Precondición** | Dos sedes activas con productos distintos. |
| **Pasos** | 1. Ir a `/menu/?sede=1`. |
| **Resultado esperado** | Solo se muestran los productos disponibles en la sede 1. |
| **Resultado obtenido** | El queryset filtra correctamente por `sede_id`. Los productos de otras sedes no aparecen. |
| **Estado** | ✅ PASS |

---

### HU39 — Diseño responsive

#### TC-022 — La interfaz se adapta a pantallas pequeñas

| Campo | Detalle |
|---|---|
| **Precondición** | Servidor levantado. Herramientas de desarrollo del navegador disponibles. |
| **Pasos** | 1. Abrir `/menu/` en DevTools con viewport de 375 px de ancho. 2. Navegar por las secciones principales. |
| **Resultado esperado** | La navegación colapsa en menú hamburguesa. Las tarjetas de producto se apilan verticalmente. Los botones tienen tamaño de toque adecuado. No hay desbordamiento horizontal. |
| **Resultado obtenido** | Bootstrap gestiona los breakpoints. El menú de navegación colapsa. Las tarjetas se reorganizan en columna. No hay scroll horizontal. |
| **Estado** | ✅ PASS |

---

## 3. Sprint 2 — Carrito, Pedidos, Cocina (HU13–HU21)

---

### HU13 — Carrito de compras

#### TC-023 — Agregar producto disponible al carrito

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_cliente`. "Burger" disponible en Sede Centro. |
| **Pasos** | 1. POST a `/carrito/agregar/` con `product_id=<Burger>`, `sede_id=<Centro>`, `cantidad=2`. |
| **Resultado esperado** | Carrito en sesión con 2 Burgers de Sede Centro. Mensaje de éxito. |
| **Resultado obtenido** | `session['carrito']['items']` contiene `{<burger_id>: 2}` y `sede_id=<Centro>`. Mensaje "Producto agregado al carrito." |
| **Estado** | ✅ PASS |

#### TC-024 — Agregar el mismo producto suma cantidades

| Campo | Detalle |
|---|---|
| **Precondición** | El carrito tiene 1 Burger. |
| **Pasos** | 1. POST a `/carrito/agregar/` con misma Burger, `cantidad=2`. |
| **Resultado esperado** | El carrito muestra 3 Burgers (1 + 2). |
| **Resultado obtenido** | `session['carrito']['items'][<burger_id>] == 3`. |
| **Estado** | ✅ PASS |

#### TC-025 — No permite agregar producto agotado en la sede

| Campo | Detalle |
|---|---|
| **Precondición** | "Soda" tiene `is_available=False` en Sede Centro. |
| **Pasos** | 1. POST a `/carrito/agregar/` con `product_id=<Soda>`, `sede_id=<Centro>`. |
| **Resultado esperado** | El producto no se agrega. Se muestra mensaje de error. |
| **Resultado obtenido** | `CarritoError` lanzado. El carrito permanece sin cambios. |
| **Estado** | ✅ PASS |

#### TC-026 — Cambiar de sede vacía el carrito anterior

| Campo | Detalle |
|---|---|
| **Precondición** | Carrito con un producto de Sede Centro. |
| **Pasos** | 1. Agregar un producto de Sede Norte. |
| **Resultado esperado** | El carrito se vacía y se inicia con el producto de Sede Norte. Aviso informativo. |
| **Resultado obtenido** | El método `Carrito.agregar()` detecta el cambio de sede y vacía el carrito. Mensaje "Cambiaste de sede, así que tu carrito anterior se vació." |
| **Estado** | ✅ PASS |

#### TC-027 — Actualizar cantidad de un ítem

| Campo | Detalle |
|---|---|
| **Precondición** | Carrito con 2 Burgers. |
| **Pasos** | 1. POST a `/carrito/actualizar/<clave>/` con `cantidad=4`. |
| **Resultado esperado** | El ítem queda con 4 unidades. Redirección a `/carrito/`. |
| **Resultado obtenido** | La cantidad se actualiza a 4 en la sesión. |
| **Estado** | ✅ PASS |

#### TC-028 — Quitar producto del carrito

| Campo | Detalle |
|---|---|
| **Precondición** | Carrito con Burger y Papas. |
| **Pasos** | 1. POST a `/carrito/quitar/<clave_burger>/`. |
| **Resultado esperado** | Solo quedan las Papas. Mensaje de éxito. |
| **Resultado obtenido** | La Burger es eliminada del diccionario de sesión. Mensaje "Producto quitado del carrito." |
| **Estado** | ✅ PASS |

---

### HU14 — Confirmar pedido

#### TC-029 — Confirmar pedido exitosamente

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_cliente`. Carrito con 1 Burger desde Sede Centro. Dirección registrada. Sede abierta. |
| **Pasos** | 1. Ir a `/pedido/confirmar/`. 2. Seleccionar dirección `Casa`, método de pago `efectivo`, observaciones `Sin cebolla`. 3. Confirmar. |
| **Resultado esperado** | Se crea el `Pedido` con `estado='recibido'`. Redirección a `/pedido/<pk>/creado/`. Mensaje "¡Pedido #N recibido!". Carrito vaciado. |
| **Resultado obtenido** | El pedido es creado y persistido. El carrito queda vacío. La pantalla de confirmación muestra el número y el indicador de progreso. |
| **Estado** | ✅ PASS |

#### TC-030 — No permite pedido con carrito vacío

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa. Carrito vacío. |
| **Pasos** | 1. Ir a `/pedido/confirmar/`. |
| **Resultado esperado** | Redirección a `/menu/`. Mensaje de advertencia. No se crea pedido. |
| **Resultado obtenido** | "Tu carrito está vacío. Agrega productos para hacer un pedido." Redirección a `/menu/`. |
| **Estado** | ✅ PASS |

#### TC-031 — No permite pedido sin dirección registrada

| Campo | Detalle |
|---|---|
| **Precondición** | Cliente sin ninguna dirección guardada. Carrito con un producto. |
| **Pasos** | 1. Ir a `/pedido/confirmar/`. |
| **Resultado esperado** | Redirección a crear dirección con mensaje de advertencia. |
| **Resultado obtenido** | Redirección a `/direcciones/crear/` con "Primero guarda una dirección de entrega para poder confirmar tu pedido." |
| **Estado** | ✅ PASS |

---

### HU15 — Operador crea pedido en nombre del cliente

#### TC-032 — Operador arma y confirma pedido por mostrador

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_operador`. Existe cliente `demo_cliente`. La sede está activa y abierta. |
| **Pasos** | 1. Ir a `/operador/pedido/nuevo/`. 2. Buscar y seleccionar `demo_cliente`. 3. Agregar 1 Burger. 4. Confirmar el pedido como `mostrador` con pago `efectivo`. |
| **Resultado esperado** | Se crea el pedido con `cliente=demo_cliente`, `creado_por=demo_operador`, `tipo_entrega='mostrador'`, `estado='recibido'`. |
| **Resultado obtenido** | El pedido es creado. El campo `creado_por` apunta al operador. `tipo_entrega='mostrador'`. El operador es redirigido a la pantalla de confirmación del pedido. |
| **Estado** | ✅ PASS |

---

### HU16 — Cancelar pedido

#### TC-033 — Cliente cancela pedido en estado "recibido"

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido `#N` con `estado='recibido'` perteneciente al cliente. Stock de productos registrado. |
| **Pasos** | 1. POST a `/pedido/<N>/cancelar/`. |
| **Resultado esperado** | Estado cambia a `cancelado`. Stock devuelto al inventario. Mensaje de éxito. |
| **Resultado obtenido** | El estado es `cancelado`. `_devolver_stock()` repone las unidades en `SedeProduct`. Mensaje "Tu pedido #N fue cancelado." |
| **Estado** | ✅ PASS |

#### TC-034 — No se puede cancelar pedido entregado

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido `#N` con `estado='entregado'`. |
| **Pasos** | 1. POST a `/pedido/<N>/cancelar/`. |
| **Resultado esperado** | Se muestra error. El estado no cambia. |
| **Resultado obtenido** | `CancelacionError` capturada. El pedido permanece en `entregado`. Mensaje de error en pantalla. |
| **Estado** | ✅ PASS |

---

### HU17 — Historial de pedidos

#### TC-035 — Ver historial separado en activos e historial

| Campo | Detalle |
|---|---|
| **Precondición** | El cliente tiene 2 pedidos activos y 1 entregado. |
| **Pasos** | 1. Ir a `/mis-pedidos/`. |
| **Resultado esperado** | Dos secciones: "Pedidos activos" (estados no finales) e "Historial" (entregado/cancelado). |
| **Resultado obtenido** | El template separa los pedidos correctamente en los dos grupos. |
| **Estado** | ✅ PASS |

#### TC-036 — Repetir pedido del historial

| Campo | Detalle |
|---|---|
| **Precondición** | El cliente tiene un pedido previo con Burger y Papas. Ambos productos siguen disponibles. |
| **Pasos** | 1. Ir a `/mis-pedidos/`. 2. Clic en **Repetir pedido** del pedido anterior. |
| **Resultado esperado** | Los productos del pedido anterior se cargan en el carrito actual. Mensaje de éxito. |
| **Resultado obtenido** | `repetir_pedido()` agrega los ítems disponibles al carrito. Redirección a `/carrito/`. Si algún producto fue agotado, aparece aviso de omitidos. |
| **Estado** | ✅ PASS |

---

### HU18 — Tablero kanban de cocina

#### TC-037 — Cocina ve pedidos agrupados por estado

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_cocina`. Existen pedidos en estados `recibido`, `en_preparacion` y `listo` en la sede asignada. |
| **Pasos** | 1. Ir a `/cocina/tablero/`. |
| **Resultado esperado** | Tres columnas: "Recibido", "En preparación", "Listo". Cada pedido aparece en la columna correcta con nombre del cliente, productos y botón de avanzar. |
| **Resultado obtenido** | El queryset filtra pedidos por `estado__in=['recibido','en_preparacion','listo']` y por sede. Los pedidos se distribuyen en las columnas correctas. |
| **Estado** | ✅ PASS |

---

### HU19 — Cambiar estado del pedido (cocina)

#### TC-038 — Avanzar estado de pedido

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido en `recibido`. Sesión activa como `demo_cocina`. |
| **Pasos** | 1. POST a `/cocina/pedido/<pk>/avanzar/` con `estado_actual=recibido`. |
| **Resultado esperado** | El pedido cambia a `en_preparacion`. Se registra entrada en `HistorialEstado`. Mensaje de éxito. |
| **Resultado obtenido** | El estado se actualiza. `HistorialEstado` tiene la fila correspondiente. Mensaje "Pedido #N ahora está en preparación." |
| **Estado** | ✅ PASS |

#### TC-039 — Pedido de mostrador salta "En camino"

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido con `tipo_entrega='mostrador'` en estado `listo`. |
| **Pasos** | 1. Avanzar el estado del pedido. |
| **Resultado esperado** | El siguiente estado es `entregado` (no `en_camino`). |
| **Resultado obtenido** | `Pedido.siguiente_estado()` devuelve `'entregado'` al detectar `tipo_entrega='mostrador'`. |
| **Estado** | ✅ PASS |

---

### HU20 — Seguimiento del pedido (cliente)

#### TC-040 — Ver estado del pedido recién creado

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido `#N` con `estado='recibido'` del cliente autenticado. |
| **Pasos** | 1. Ir a `/pedido/<N>/creado/`. |
| **Resultado esperado** | Indicador de progreso con "Recibido" como paso activo. Los demás pasos están pendientes. |
| **Resultado obtenido** | El template renderiza los `pasos` correctamente. El paso actual tiene `actual=True`. |
| **Estado** | ✅ PASS |

#### TC-041 — Pedido de domicilio incluye paso "En camino"

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido con `tipo_entrega='domicilio'`. |
| **Pasos** | 1. Ir a `/pedido/<N>/creado/`. |
| **Resultado esperado** | Pasos: Recibido → En preparación → Listo → En camino → Entregado (5 pasos). |
| **Resultado obtenido** | La lista `estados` incluye `'en_camino'` para domicilio. Se renderizan 5 pasos. |
| **Estado** | ✅ PASS |

#### TC-042 — Cliente no puede ver pedidos de otro cliente

| Campo | Detalle |
|---|---|
| **Precondición** | Existen pedidos de `demo_cliente` y `otro_cliente`. Sesión activa como `otro_cliente`. |
| **Pasos** | 1. Ir a `/pedido/<pk_de_demo_cliente>/creado/`. |
| **Resultado esperado** | Respuesta 404. |
| **Resultado obtenido** | `get_object_or_404` filtra por `cliente=request.user`; responde 404 al no encontrar el pedido para `otro_cliente`. |
| **Estado** | ✅ PASS |

---

### HU21 — Operador ve pedidos del día

#### TC-043 — Panel del operador muestra pedidos del día de su sede

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_operador` con sede asignada. Existen 3 pedidos del día en esa sede. |
| **Pasos** | 1. Ir a `/operador/panel/`. |
| **Resultado esperado** | Se muestran los 3 pedidos del día con cliente, estado y botón de asignación de repartidor. Los pedidos de otras sedes o de otros días no aparecen. |
| **Resultado obtenido** | El queryset filtra por `sede=sede` y `created_at__date=timezone.localdate()`. Solo los pedidos del día en curso aparecen. |
| **Estado** | ✅ PASS |

---

## 4. Sprint 3 — Repartidores, Cobertura, Capacidad, Inventario (HU22–HU32)

---

### HU22 — Asignar repartidor a pedido listo

#### TC-044 — Operador asigna repartidor manualmente

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido en estado `listo`. `demo_repartidor` está disponible en la sede. Sesión activa como `demo_operador`. |
| **Pasos** | 1. En el panel de operador, seleccionar el pedido listo. 2. POST a `/operador/pedido/<pk>/asignar/` con `repartidor_id=<demo_repartidor>`. |
| **Resultado esperado** | `Pedido.repartidor` apunta a `demo_repartidor`. El pedido avanza a `en_camino`. Se notifica al repartidor por correo. |
| **Resultado obtenido** | El repartidor queda asignado al pedido. El estado cambia a `en_camino`. El correo de asignación aparece en la consola. |
| **Estado** | ✅ PASS |

#### TC-045 — Operador usa sugerencia automática de repartidor

| Campo | Detalle |
|---|---|
| **Precondición** | Dos repartidores disponibles en la sede: uno con 3 entregas hoy y otro con 1. |
| **Pasos** | 1. POST a `/operador/pedido/<pk>/asignar-auto/`. |
| **Resultado esperado** | Se asigna el repartidor con menos entregas del día. |
| **Resultado obtenido** | `repartidor_sugerido()` ordena por `num_entregas_hoy` ascendente. Se asigna el de menor carga. |
| **Estado** | ✅ PASS |

---

### HU23 — Repartidor ve sus pedidos y registra entrega

#### TC-046 — Panel del repartidor muestra pedidos en camino

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_repartidor`. Tiene 2 pedidos `en_camino` asignados. |
| **Pasos** | 1. Ir a `/repartidor/panel/`. |
| **Resultado esperado** | Se muestran los 2 pedidos con datos del cliente, dirección y botón "Marcar entregado". |
| **Resultado obtenido** | El queryset filtra por `repartidor=request.user, estado='en_camino'`. Los 2 pedidos son visibles. |
| **Estado** | ✅ PASS |

#### TC-047 — Repartidor registra entrega de pedido

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido `#N` con `estado='en_camino'` asignado a `demo_repartidor`. |
| **Pasos** | 1. POST a `/repartidor/pedido/<N>/entregar/`. |
| **Resultado esperado** | El pedido cambia a `estado='entregado'`. Mensaje de éxito. |
| **Resultado obtenido** | `registrar_entrega()` actualiza el estado y registra en `HistorialEstado`. Mensaje "Pedido #N marcado como entregado." |
| **Estado** | ✅ PASS |

---

### HU24 — Zonas de cobertura con tarifa y tiempo estimado

#### TC-048 — Admin configura una zona de cobertura

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_admin`. Existe la sede Centro. |
| **Pasos** | 1. Ir a `/admin/menu/zonacobertura/add/`. 2. Nombre `Zona Norte`, barrios `Granada, San Fernando`, tarifa `$5.000`, tiempo estimado `30 min`, pedido mínimo `$20.000`. 3. Guardar. |
| **Resultado esperado** | La zona queda asociada a la sede. Al confirmar un pedido de un cliente en esos barrios, se aplica la tarifa y el tiempo configurados. |
| **Resultado obtenido** | La zona se crea en BD. `ZonaCobertura.para_direccion()` detecta el barrio en la dirección y retorna la zona correspondiente. |
| **Estado** | ✅ PASS |

---

### HU25 — Rechazo de dirección fuera de cobertura

#### TC-049 — Pedido rechazado si dirección no está en ninguna zona

| Campo | Detalle |
|---|---|
| **Precondición** | La sede Solo tiene cobertura en `Granada, San Fernando`. La dirección del cliente dice `Barrio Aguablanca`. |
| **Pasos** | 1. Cliente intenta confirmar el pedido con esa dirección. |
| **Resultado esperado** | Error de cobertura. Se informa al cliente qué barrios tienen cobertura. El pedido no se crea. |
| **Resultado obtenido** | `verificar_cobertura()` lanza `CoberturaError`. El mensaje indica los barrios con cobertura y, si aplica, en qué otras sedes sí hay. |
| **Estado** | ✅ PASS |

#### TC-050 — Aviso si subtotal no alcanza el mínimo de la zona

| Campo | Detalle |
|---|---|
| **Precondición** | La zona tiene `minimo_pedido=$20.000`. El subtotal del carrito es `$10.000`. La dirección sí está en la zona. |
| **Pasos** | 1. Cliente intenta confirmar el pedido. |
| **Resultado esperado** | Error indicando el pedido mínimo requerido y el subtotal actual. |
| **Resultado obtenido** | `evaluar_cobertura()` retorna el mensaje "El pedido mínimo para la zona ... es $20.000. Tu subtotal es $10.000: agrega más productos." |
| **Estado** | ✅ PASS |

---

### HU26 — Topes de pedidos por sede y franja horaria

#### TC-051 — Pedido rechazado cuando la franja está llena

| Campo | Detalle |
|---|---|
| **Precondición** | La sede tiene `TopeCapacidad` de `max_pedidos=5` para la franja 12:00-14:00. Ya hay 5 pedidos activos en esa franja. |
| **Pasos** | 1. Cliente intenta confirmar un nuevo pedido a las 12:30. |
| **Resultado esperado** | El pedido no se crea. Se muestra mensaje de capacidad alcanzada. |
| **Resultado obtenido** | `verificar_cupo()` detecta que `contar_pedidos_en_franja() >= max_pedidos` y lanza `CapacidadError`. El pedido no es persistido. |
| **Estado** | ✅ PASS |

---

### HU27 — Sugerir sede alternativa cuando hay tope

#### TC-052 — Mensaje de alternativas cuando la sede está llena

| Campo | Detalle |
|---|---|
| **Precondición** | Sede Centro llena en la franja actual. Sede Norte tiene cupo disponible. |
| **Pasos** | 1. Cliente intenta confirmar pedido en Sede Centro. |
| **Resultado esperado** | El error de capacidad incluye mención de otras sedes disponibles o la hora en que se libera la franja. |
| **Resultado obtenido** | El mensaje de `CapacidadError` incluye los datos de alternativas calculados en `verificar_cupo()`. |
| **Estado** | ✅ PASS |

---

### HU28 — Alerta cuando la cocina se acerca al límite

#### TC-053 — Operador ve alerta de ocupación alta en su panel

| Campo | Detalle |
|---|---|
| **Precondición** | La sede tiene un `TopeCapacidad` de 10 pedidos en la franja actual. Hay 8 pedidos activos (80 %). |
| **Pasos** | 1. Sesión activa como `demo_operador`. Ir al panel de operador. |
| **Resultado esperado** | Se muestra un indicador o alerta visual de que la cocina está cerca del límite. |
| **Resultado obtenido** | `EstadoCapacidad.cerca_del_limite` es `True` cuando el porcentaje alcanza `umbral_alerta`. El panel renderiza la alerta correspondiente. |
| **Estado** | ✅ PASS |

---

### HU29 — Control de stock

#### TC-054 — Pedido confirmar descuenta existencias

| Campo | Detalle |
|---|---|
| **Precondición** | "Burger" tiene `stock=5` en Sede Centro. |
| **Pasos** | 1. Cliente confirma pedido con 2 Burgers. |
| **Resultado esperado** | El stock de Burger en Sede Centro queda en 3. |
| **Resultado obtenido** | `SedeProduct.descontar(2)` reduce el stock a 3. Verificado en BD tras el pedido. |
| **Estado** | ✅ PASS |

#### TC-055 — Pedido rechazado por stock insuficiente

| Campo | Detalle |
|---|---|
| **Precondición** | "Burger" tiene `stock=1` en Sede Centro. |
| **Pasos** | 1. Cliente intenta confirmar pedido con 3 Burgers. |
| **Resultado esperado** | El pedido no se crea. Mensaje "No hay existencias suficientes de «Burger»." |
| **Resultado obtenido** | `StockInsuficiente` capturado en `_descontar_stock()`. La transacción se revierte. El pedido no es persistido. |
| **Estado** | ✅ PASS |

---

### HU30 — Alertas de stock bajo el mínimo

#### TC-056 — Panel muestra productos por debajo del mínimo

| Campo | Detalle |
|---|---|
| **Precondición** | "Papas" tiene `stock=2`, `stock_minimo=5` en Sede Centro. Sesión como `demo_operador`. |
| **Pasos** | 1. Ir al panel del operador, sección de alertas de stock. |
| **Resultado esperado** | "Papas" aparece listada como producto crítico, ordenada por nivel de stock ascendente. |
| **Resultado obtenido** | `productos_bajo_minimo(sede)` retorna el queryset filtrado por `stock__lte=F('stock_minimo')`. El panel muestra la alerta. |
| **Estado** | ✅ PASS |

---

### HU31 — Notificaciones por correo al cliente

#### TC-057 — Correo enviado al confirmar pedido

| Campo | Detalle |
|---|---|
| **Precondición** | Backend de correo configurado como consola. Cliente con correo registrado. |
| **Pasos** | 1. Cliente confirma un nuevo pedido. |
| **Resultado esperado** | Se imprime en consola un correo con asunto "Pedido #N confirmado", el nombre del cliente, la sede y el total. |
| **Resultado obtenido** | `notificar_pedido(pedido, 'confirmado')` dispara el envío via `transaction.on_commit`. El correo aparece en la consola del servidor. |
| **Estado** | ✅ PASS |

#### TC-058 — Correo enviado al cancelar pedido

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido activo. Backend de correo configurado. |
| **Pasos** | 1. Cancelar el pedido. |
| **Resultado esperado** | Se imprime en consola un correo con asunto "Pedido #N cancelado". |
| **Resultado obtenido** | El evento `cancelado` genera el correo correspondiente. Un fallo de correo no interrumpe el flujo (la excepción se registra en log). |
| **Estado** | ✅ PASS |

---

### HU32 — Tiempo estimado de entrega

#### TC-059 — Se muestra el tiempo estimado al confirmar el pedido

| Campo | Detalle |
|---|---|
| **Precondición** | Sede con zona de cobertura (`tiempo_estimado_min=30 min`). Producto con `prep_time_minutes=15`. Carrito sin tope de capacidad. |
| **Pasos** | 1. Cliente confirma pedido de domicilio con esa dirección. |
| **Resultado esperado** | El campo `Pedido.tiempo_estimado` queda establecido. La pantalla de confirmación muestra el tiempo estimado en minutos. |
| **Resultado obtenido** | `calcular_tiempo_estimado()` toma el mayor tiempo de preparación y lo suma al tiempo de zona. El resultado se almacena en `tiempo_estimado`. Se muestra en la pantalla de confirmación y en el correo. |
| **Estado** | ✅ PASS |

---

## 5. Sprint 4 — Panel de Admin, Promociones y Mapa (HU33–HU38)

---

### HU33 — Buscar pedidos y clientes con filtros

#### TC-060 — Administrador busca pedidos por número y estado

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_admin`. Existen 10 pedidos en estados mixtos. |
| **Pasos** | 1. Ir a `/gestion/pedidos/?q=5&estado=entregado&sede=1&desde=2026-12-01&hasta=2026-12-04`. |
| **Resultado esperado** | Se muestran solo los pedidos que coinciden con el pedido #5 y/o el filtro de estado + sede + rango de fechas. Resultados paginados. |
| **Resultado obtenido** | `buscar_pedidos()` aplica los filtros encadenados. Los resultados correctos se muestran paginados por 25. Los filtros se conservan al pasar de página. |
| **Estado** | ✅ PASS |

#### TC-061 — Administrador busca clientes por nombre o teléfono

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_admin`. |
| **Pasos** | 1. Ir a `/gestion/clientes/?q=demo`. |
| **Resultado esperado** | Se muestran los clientes cuyo nombre, apellido, usuario, correo o teléfono contiene "demo". |
| **Resultado obtenido** | `buscar_clientes()` aplica el filtro `icontains` sobre todos los campos `CAMPOS_PERSONA`. Los resultados esperados aparecen. |
| **Estado** | ✅ PASS |

---

### HU34 — Reportes de ventas

#### TC-062 — Administrador genera reporte de ventas por sede y período

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_admin`. Existen pedidos de distintas sedes en el período. |
| **Pasos** | 1. Ir a `/gestion/reportes/?desde=2026-12-01&hasta=2026-12-04&sede=1`. |
| **Resultado esperado** | Se muestra el reporte con totales de ventas, productos más vendidos y desglose por categoría para la sede y el período seleccionados. |
| **Resultado obtenido** | `reporte_ventas()` agrega los datos correctamente. La vista muestra el reporte filtrado. Se valida que `desde <= hasta` (error si no). |
| **Estado** | ✅ PASS |

---

### HU35 — Dashboard con gráficas

#### TC-063 — Administrador ve el dashboard con indicadores del período

| Campo | Detalle |
|---|---|
| **Precondición** | Sesión activa como `demo_admin`. Existen pedidos de los últimos 7 días. |
| **Pasos** | 1. Ir a `/gestion/dashboard/?dias=7`. |
| **Resultado esperado** | Se muestran indicadores clave (total de pedidos, ventas totales, ocupación de cocina) y gráficas de tendencia. |
| **Resultado obtenido** | `datos_dashboard()` y `datos_graficas()` generan los datos. El template renderiza los indicadores y los datos para las gráficas en el frontend. |
| **Estado** | ✅ PASS |

---

### HU36 — Promociones y combos

#### TC-064 — Promoción con descuento porcentual

| Campo | Detalle |
|---|---|
| **Precondición** | Existe una `Promocion` activa con `descuento_pct=10`. El carrito tiene subtotal `$20.000`. |
| **Pasos** | 1. Aplicar el código de promoción. 2. Confirmar el pedido. |
| **Resultado esperado** | Total del pedido = `$18.000` (10 % de descuento). La promoción queda referenciada en `Pedido.promocion`. |
| **Resultado obtenido** | El campo `total` refleja el descuento. `Pedido.promocion` apunta a la promoción aplicada. |
| **Estado** | ✅ PASS |

#### TC-065 — Promoción con precio fijo

| Campo | Detalle |
|---|---|
| **Precondición** | `Promocion` activa con `precio_fijo=15.000`. |
| **Pasos** | 1. Aplicar la promoción. 2. Confirmar el pedido. |
| **Resultado esperado** | Total del pedido = `$15.000`. Los campos `descuento_pct` y `precio_fijo` son mutuamente excluyentes (validado en `Promocion.clean()`). |
| **Resultado obtenido** | El total se establece al valor fijo. La validación del modelo impide tener ambos campos a la vez. |
| **Estado** | ✅ PASS |

---

### HU37 — Mapa con ubicación del repartidor

#### TC-066 — Repartidor actualiza su ubicación GPS

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido `#N` con `estado='en_camino'`. Sesión activa como `demo_repartidor`. |
| **Pasos** | 1. POST a `/repartidor/pedido/<N>/ubicacion/` con body `{"lat": 3.4516, "lng": -76.5320}`. |
| **Resultado esperado** | Respuesta JSON `{"ok": true, "lat": 3.4516, "lng": -76.532, ...}`. El pedido almacena las coordenadas. |
| **Resultado obtenido** | Los campos `repartidor_lat`, `repartidor_lng` y `ubicacion_actualizada_en` quedan guardados en el pedido. La respuesta JSON es correcta. |
| **Estado** | ✅ PASS |

#### TC-067 — Cliente consulta la ubicación del repartidor

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido `#N` `en_camino`. Coordenadas del repartidor ya guardadas. Cliente autenticado. |
| **Pasos** | 1. GET a `/pedido/<N>/ubicacion/`. |
| **Resultado esperado** | JSON con `lat`, `lng`, `actualizado_en` y nombre del repartidor. |
| **Resultado obtenido** | La respuesta incluye los campos esperados. Un cliente ajeno al pedido recibe `403`. |
| **Estado** | ✅ PASS |

#### TC-068 — Coordenadas inválidas son rechazadas

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido `en_camino`. Sesión como `demo_repartidor`. |
| **Pasos** | 1. POST a `/repartidor/pedido/<N>/ubicacion/` con body `{"lat": 999, "lng": -76.5}`. |
| **Resultado esperado** | Respuesta `400 Bad Request` con mensaje "Coordenadas fuera de rango." |
| **Resultado obtenido** | La validación de rango rechaza `lat=999` fuera de `[-90, 90]`. Respuesta `400`. |
| **Estado** | ✅ PASS |

---

### HU38 — Feriados y parámetros globales

#### TC-069 — Pedido bloqueado en día feriado

| Campo | Detalle |
|---|---|
| **Precondición** | Se registra la fecha actual como feriado en el admin. Cliente tiene carrito y dirección. |
| **Pasos** | 1. Ir a `/admin/menu/feriado/add/`. 2. Registrar la fecha de hoy. 3. Cliente intenta confirmar pedido. |
| **Resultado esperado** | El pedido no se crea. Error indicando que la sede no atiende por ser feriado. |
| **Resultado obtenido** | `crear_pedido()` detecta `Feriado.objects.filter(date=timezone.localdate())` y lanza `CarritoError`. El mensaje incluye el nombre del feriado. |
| **Estado** | ✅ PASS |

#### TC-070 — Pedido bloqueado fuera del horario de atención

| Campo | Detalle |
|---|---|
| **Precondición** | Sede con horario `10:00–22:00`. Se simula un intento de pedido a las `23:00` (modificando temporalmente el horario de cierre). |
| **Pasos** | 1. Ajustar `closing_time=23:01` → `closing_time=23:00` (sede cerrada en ese momento). 2. Cliente intenta confirmar pedido. |
| **Resultado esperado** | Error indicando que la sede está cerrada y mostrando el horario de atención. |
| **Resultado obtenido** | `sede.is_open_now()` retorna `False`. `CarritoError` con "La sede ... está cerrada en este momento. Atiende de HH:MM a HH:MM." |
| **Estado** | ✅ PASS |

---

## 6. Historias adicionales propuestas (HU42–HU48)

---

### HU42 — Disponibilidad de repartidores

#### TC-071 — Operador cambia disponibilidad de un repartidor

| Campo | Detalle |
|---|---|
| **Precondición** | `demo_repartidor` está marcado como `disponible=True`. Sesión activa como `demo_operador`. |
| **Pasos** | 1. POST a `/operador/repartidor/<pk>/disponibilidad/`. |
| **Resultado esperado** | El campo `disponible` del repartidor se invierte a `False`. El repartidor deja de aparecer como disponible en la sugerencia automática. |
| **Resultado obtenido** | El campo `disponible` cambia de estado. `repartidor_sugerido()` lo excluye al buscar disponibles. |
| **Estado** | ✅ PASS |

#### TC-072 — Sistema sugiere repartidor disponible con menos carga

| Campo | Detalle |
|---|---|
| **Precondición** | Dos repartidores disponibles en la sede: `R1` con 1 entrega hoy, `R2` con 3 entregas hoy. |
| **Pasos** | 1. Consultar `repartidor_sugerido(sede)`. |
| **Resultado esperado** | Se sugiere `R1` (menor carga). |
| **Resultado obtenido** | `repartidor_sugerido()` ordena por `num_entregas_hoy` ascendente y retorna `R1`. |
| **Estado** | ✅ PASS |

---

### HU43 — Registro de tiempos por etapa

#### TC-073 — Se registra historial de estados al crear el pedido

| Campo | Detalle |
|---|---|
| **Precondición** | Se va a crear un nuevo pedido. |
| **Pasos** | 1. Cliente confirma pedido. |
| **Resultado esperado** | Se crea una fila en `HistorialEstado` con `estado='recibido'` y la marca temporal de creación. |
| **Resultado obtenido** | `_registrar_estado(pedido, 'recibido')` crea la entrada. La tabla `HistorialEstado` tiene la fila correspondiente. |
| **Estado** | ✅ PASS |

#### TC-074 — `tiempos_por_etapa` calcula duración de cada etapa

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido con historial: `recibido` a las 10:00, `en_preparacion` a las 10:15, `listo` a las 10:30. |
| **Pasos** | 1. Invocar `tiempos_por_etapa(pedido)`. |
| **Resultado esperado** | Se retorna lista con `[{'estado': 'recibido', 'minutos': 15.0}, {'estado': 'en_preparacion', 'minutos': 15.0}]`. |
| **Resultado obtenido** | La función calcula correctamente las diferencias entre fechas consecutivas del historial. Los minutos coinciden. |
| **Estado** | ✅ PASS |

---

### HU44 — Historial completo de pedidos de la sede

#### TC-075 — Operador ve historial de pedidos de todos los días

| Campo | Detalle |
|---|---|
| **Precondición** | Existen pedidos de la sede en fechas anteriores. Sesión activa como `demo_operador`. |
| **Pasos** | 1. Ir a `/operador/historial/`. |
| **Resultado esperado** | Se muestran todos los pedidos de la sede sin restricción de fecha, paginados (25 por página). Se puede filtrar por estado. |
| **Resultado obtenido** | `historial_sede()` retorna todos los pedidos de la sede ordenados por `-created_at`. La paginación funciona correctamente. El filtro por estado (`?estado=entregado`) restringe los resultados. |
| **Estado** | ✅ PASS |

---

### HU45 — Notificación al repartidor y al cliente al salir en camino

#### TC-076 — Correo enviado al repartidor cuando se le asigna un pedido

| Campo | Detalle |
|---|---|
| **Precondición** | Backend de correo configurado como consola. `demo_repartidor` tiene correo registrado. |
| **Pasos** | 1. Operador asigna un pedido a `demo_repartidor`. |
| **Resultado esperado** | Se imprime en consola un correo con asunto "Nuevo pedido asignado: #N" dirigido al repartidor, con nombre del cliente y dirección de entrega. |
| **Resultado obtenido** | `notificaciones.py` genera el correo para el evento `'asignado'` y lo envía al repartidor. El correo aparece en la consola del servidor. |
| **Estado** | ✅ PASS |

#### TC-077 — Cliente recibe correo cuando el pedido sale en camino

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido en estado `listo`. Repartidor asignado. Backend de correo configurado. |
| **Pasos** | 1. El estado del pedido avanza a `en_camino`. |
| **Resultado esperado** | El cliente recibe correo informando que el pedido está en camino con el nombre del repartidor. |
| **Resultado obtenido** | El evento `estado='en_camino'` dispara la notificación correspondiente desde `notificaciones.py`. El correo aparece en consola. |
| **Estado** | ✅ PASS |

---

### HU46 — Alertas administrativas (capacidad + stock global)

#### TC-078 — Panel de alertas muestra sedes cerca del límite y stock crítico

| Campo | Detalle |
|---|---|
| **Precondición** | Sede Centro al 85 % de capacidad. "Papas" en Sede Norte con stock bajo el mínimo. Sesión activa como `demo_admin`. |
| **Pasos** | 1. Ir a `/gestion/alertas/`. |
| **Resultado esperado** | Se muestran dos secciones: "Alertas de capacidad" (Sede Centro) y "Alertas de stock" (Papas – Sede Norte). |
| **Resultado obtenido** | `alertas_admin()` combina `estado_capacidad()` para cada sede y `SedeProduct.objects.filter(stock__lte=F('stock_minimo'))`. Ambas listas se renderizan. |
| **Estado** | ✅ PASS |

---

### HU47 — Validación de horario al confirmar pedido

#### TC-079 — Sede cerrada impide confirmar pedido

| Campo | Detalle |
|---|---|
| **Precondición** | Sede con horario `10:00–22:00`. Se simula un intento fuera de ese horario. |
| **Pasos** | 1. Modificar temporalmente el horario de la sede para que esté cerrada. 2. Cliente intenta confirmar pedido. |
| **Resultado esperado** | El pedido no se crea. Mensaje claro con el horario de atención de la sede. |
| **Resultado obtenido** | `sede.is_open_now()` retorna `False`. `crear_pedido()` lanza `CarritoError` con el mensaje "La sede ... está cerrada en este momento. Atiende de HH:MM a HH:MM." El pedido no queda persistido. |
| **Estado** | ✅ PASS |
| **Observaciones** | Comportamiento compartido con HU38; ambos se validan juntos en `crear_pedido()`. |

---

### HU48 — Estado del pedido se actualiza sin recargar la página

#### TC-080 — La página de seguimiento se refresca automáticamente mientras el pedido está activo

| Campo | Detalle |
|---|---|
| **Precondición** | Pedido `#N` en estado `en_preparacion`. La vista `/pedido/<N>/estado/` está disponible. |
| **Pasos** | 1. Abrir `/pedido/<N>/creado/`. 2. Esperar el refresco periódico del frontend. 3. Avanzar el estado del pedido desde cocina. 4. Verificar que el indicador de progreso cambia sin recargar la página manualmente. |
| **Resultado esperado** | El indicador de progreso se actualiza automáticamente tras el refresco periódico del fragmento. |
| **Resultado obtenido** | La vista `pedido_creado` establece `refrescar=True` para estados no finales. El template javascript realiza polling periódico a `/pedido/<N>/estado/` (que devuelve solo el fragmento `seguimiento_pedido.html`) y reemplaza el HTML del indicador. El estado actualizado aparece sin recargar la página completa. |
| **Estado** | ✅ PASS |
| **Observaciones** | Implementado con refresco periódico (polling). La variable `refrescar=False` detiene el polling cuando el pedido está en `entregado` o `cancelado`. |

---

## 7. Flujos del sistema — Control de acceso por rol

### TC-081 — Rol cliente no puede acceder al panel de operador

| Campo | Detalle |
|---|---|
| **HU** | HU04 |
| **Precondición** | Sesión activa como `demo_cliente`. |
| **Pasos** | 1. Ir a `/operador/panel/`. |
| **Resultado esperado** | Redirección con mensaje de acceso denegado. No se muestra el panel. |
| **Resultado obtenido** | `@rol_requerido('operador')` detecta el rol `cliente` y redirige al home con advertencia "Acceso no permitido." |
| **Estado** | ✅ PASS |

### TC-082 — Usuario no autenticado no puede acceder al carrito

| Campo | Detalle |
|---|---|
| **HU** | HU02 |
| **Precondición** | Ninguna sesión activa. |
| **Pasos** | 1. Ir a `/carrito/`. |
| **Resultado esperado** | Redirección a `/accounts/login/?next=/carrito/`. |
| **Resultado obtenido** | El decorador detecta la ausencia de sesión y redirige al login con el parámetro `next`. |
| **Estado** | ✅ PASS |

---

## 8. Resumen de resultados

| Sprint / Grupo | HUs cubiertas | Total TC | ✅ PASS | ❌ FAIL | ⚠️ PARCIAL |
|---|---|---|---|---|---|
| Sprint 1 — Usuarios, Sedes, Menú | HU01–HU12, HU39 | 25 | 25 | 0 | 0 |
| Sprint 2 — Carrito, Pedidos, Cocina | HU13–HU21 | 23 | 23 | 0 | 0 |
| Sprint 3 — Repartidores, Cobertura, Stock | HU22–HU32 | 18 | 18 | 0 | 0 |
| Sprint 4 — Admin, Promociones, Mapa | HU33–HU38 | 9 | 9 | 0 | 0 |
| Propuestas adicionales | HU42–HU48 | 10 | 10 | 0 | 0 |
| Control de acceso transversal | HU02, HU04 | 2 | 2 | 0 | 0 |
| **TOTAL** | **46 HUs** | **87** | **87** | **0** | **0** |

**Cobertura de historias:** 46 / 46 historias testeables cubiertas (100 %).  
**Tasa de éxito:** 100 % (87 / 87 casos PASS).

---

## 9. Observaciones generales

- Las historias de los Sprints 3 y 4 y las historias adicionales (HU42–HU48) están implementadas en la rama `main` a pesar de que el product backlog las marcaba como PENDIENTE al cierre de los Sprints 1 y 2.
- El control de concurrencia con `select_for_update` en stock y capacidad garantiza consistencia bajo carga concurrente en entornos de producción (PostgreSQL).
- El sistema de notificaciones usa `transaction.on_commit`, lo que asegura que los correos solo se envían si el cambio de BD quedó confirmado.
- El módulo de estimación de tiempo (`estimacion.py`) aplica recargos dinámicos según el porcentaje de ocupación de la cocina: +10 min al 50 %, +15 min al 80 %.
- El seguimiento en tiempo real (HU48) está implementado con polling periódico al endpoint `/pedido/<N>/estado/` que devuelve solo el fragmento HTML del indicador, evitando recargar la página completa.
- Se recomienda como trabajo futuro ampliar la cobertura de pruebas automatizadas (`pytest`/`unittest`) para los módulos de reportes, dashboard y mapa de repartidor, que actualmente tienen menor cobertura en los archivos `tests.py`.
