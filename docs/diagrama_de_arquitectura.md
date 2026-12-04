# Arquitectura del Sistema y Modelo de Datos - DomiPedidosX

Este documento describe la arquitectura de software y el modelo entidad-relación (ER) de **DomiPedidosX** al cierre del Sprint 4. El sistema está construido de forma modular bajo el framework **Django** siguiendo el patrón **MTV (Model-Template-View)** con renderizado del lado del servidor (SSR) complementado con endpoints JSON asíncronos (seguimiento en vivo, geolocalización de repartidor y cálculo dinámico de domicilios).

---

## 1. Diagrama de Arquitectura del Sistema

```mermaid
flowchart TD
    %% Actores
    Cliente["Cliente (Web / Móvil)"]
    Operador["Operador de Sede (PC / Tablet)"]
    Cocina["Cocina (Tablero Kanban)"]
    Repartidor["Repartidor (Panel GPS / Ruta)"]
    Admin["Administrador (Panel Admin / Reportes)"]

    Internet(("HTTP / HTTPS"))

    %% Capa Frontend / Cliente
    subgraph Frontend ["Capa de Presentación (Cliente)"]
        Templates["Templates HTML5 + Bootstrap 5"]
        JS["JavaScript (seguimiento-pedido.js, mapa-repartidor.js)"]
        Leaflet["Leaflet.js (Mapa Interactivo)"]
    end

    %% Capa Django
    subgraph DjangoApp ["Servidor Django - Arquitectura MTV"]
        URLs["Enrutador Principal (domipedidos/urls.py)"]

        subgraph Apps ["Aplicaciones Modulares"]
            UsersApp["App: users\n(Auth, Roles, Direcciones)"]
            MenuApp["App: menu\n(Sedes, Catálogo, Zonas, Topes, Promociones)"]
            PedidosApp["App: pedidos\n(Carrito, Órdenes, Cocina, Operador, Repartidor, Reportes)"]
        end

        Services["Capa de Servicios y Reglas\n(services.py, capacidad.py, cobertura.py,\nestimacion.py, reportes_ventas.py, notificaciones.py)"]
        ORM["Django ORM (models.py)"]
    end

    %% Capa de Datos y Servicios Externos
    subgraph Infra ["Persistencia y Servicios Externos"]
        DB[("Base de Datos Relacional\nSQLite (Dev) / PostgreSQL (Prod)")]
        Media["Almacenamiento de Archivos\n(Imágenes de Productos y Categorías)"]
        SMTP["Servidor SMTP\n(Notificaciones y Recuperación de Clave)"]
        MapTiles["Proveedor de Teselas de Mapa\n(Esri / OpenStreetMap)"]
    end

    %% Conexiones Actores
    Cliente --> Internet
    Operador --> Internet
    Cocina --> Internet
    Repartidor --> Internet
    Admin --> Internet

    %% Flujo Web y JSON
    Internet <--> Templates
    Internet <--> JS
    JS <--> Leaflet
    Leaflet <--> MapTiles

    Templates <--> URLs
    JS <-->|"Fetch JSON (Polling / GPS)"| URLs

    URLs --> UsersApp
    URLs --> MenuApp
    URLs --> PedidosApp

    UsersApp --> Services
    MenuApp --> Services
    PedidosApp --> Services

    Services <--> ORM
    ORM <--> DB
    MenuApp <--> Media
    Services --> SMTP