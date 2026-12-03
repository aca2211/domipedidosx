# DomiPedidosX 
![Logo DomiPedidosX](docs/img/logo.jpeg)

Sistema Web de Gestión de Pedidos y Domicilios para Restaurantes. Proyecto académico para la asignatura de Desarrollo de Software I (2026-II) - Universidad del Valle.

## Integrantes del Equipo

* **Miguel Ángel Martinez Eraso:** Product Owner & UX/UI
* **Alejandro Cardona Arellano:** Scrum Master & DevOps
* **Juan Manuel Muñoz Delgado:** Backend & DB Engineer
* **Juan Camilo Ramos Hoyos:** Backend Feature Developer
* **Andres Muñoz Moreno:** Frontend Feature Developer

## Stack Tecnológico

* **Backend:** Python 3.14, Django
* **Base de Datos:** SQLite (Desarrollo) / PostgreSQL (Producción)
* **Frontend:** HTML5, CSS3, JavaScript, Bootstrap

# Manual de Instalación - DomiPedidosX

Este manual describe los pasos necesarios para descargar, configurar y ejecutar el entorno de desarrollo local de DomiPedidosX.

## Pre-requisitos
Asegúrese de tener instalado en su sistema operativo:
* **Python 3.12.3**
* **Git**
* Entorno virtual de Python (`venv`)

## Pasos de Instalación

**1. Clonar el repositorio y acceder a la rama de desarrollo**
```bash
git clone https://github.com/tu-usuario/domipedidosx.git
cd domipedidosx
git checkout develop
```

**2. Crear y activar el entorno virtual**
```bash
python -m venv venv
# En Windows:
venv\Scripts\activate
# En Mac/Linux:
source venv/bin/activate
```

**3. Instalar dependencias**
```bash
pip install -r requirements.txt
```

**4. Configurar variables de entorno**
En desarrollo local no necesita configurar nada: el proyecto arranca con `DEBUG=True` por defecto. Variables disponibles:
* `DEBUG`: `True` o `False`. Por defecto es `True` en local y `False` en Render.
* `SECRET_KEY`: clave secreta de Django. Si no se define, se usa una clave de desarrollo que no debe usarse en producción.
* `ALLOWED_HOSTS`: hosts permitidos, separados por coma (por defecto `localhost,127.0.0.1`).
* `DATABASE_URL`: URL de PostgreSQL. Si no se define, se usa SQLite.

**5. Preparar la Base de Datos (SQLite)**
Ejecute las migraciones para generar las tablas `users`, `menu` y `pedidos`:
```bash
python manage.py migrate
```

**6. Cargar Datos de Demostración (Recomendado)**
El equipo ha preparado un script que inyecta Sedes, Productos, Usuarios (por rol) y Pedidos de prueba. Ejecute:
```bash
python manage.py cargar_demo
```
*Esto generará automáticamente los siguientes usuarios (con la contraseña `demo1234`):*
* `demo_cliente` (Rol Cliente)
* `demo_operador` (Rol Operador)
* `demo_cocina` (Rol Cocina)
* `demo_admin` (Rol Admin)

**7. Recolectar archivos estáticos**
En local no es necesario, porque con `DEBUG=True` Django sirve los estáticos directamente. Solo hace falta si fuerza `DEBUG=False`:
```bash
python manage.py collectstatic
```

**8. Levantar el Servidor**
```bash
python manage.py runserver
```
Acceda a la aplicación abriendo un navegador web en `http://localhost:8000`.

## Despliegue

La aplicación está desplegada en Render. La configuración de despliegue está en `render.yaml` y `build.sh`.

**Notas:**
* El plan gratuito de la base de datos tiene vigencia limitada; verifique la política vigente de Render antes de depender de ella.
* El servicio gratuito entra en reposo tras 15 minutos sin uso.
* Las imágenes subidas se guardan en el disco del servidor y se pierden en cada redespliegue.

## Flujo de Trabajo (Git Flow)

Trabajaremos estrictamente con Pull Requests (PR). Por favor, crea una rama `feature/nombre-de-la-tarea` a partir de `develop` y envía tu PR hacia `develop`.
