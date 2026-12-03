 🛒 Mi Tienda — Sistema de gestión de inventario y ventas

Aplicación web hecha con **FastAPI** para administrar una tienda: productos, clientes, trabajadores y ventas, con un panel de indicadores y un historial de cambios. Proyecto del curso de **Desarrollo de Software**.

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.141-009688?logo=fastapi&logoColor=white)
![SQLModel](https://img.shields.io/badge/SQLModel-ORM-red)
![Bulma](https://img.shields.io/badge/Bulma-CSS-00D1B2?logo=bulma&logoColor=white)

---

 ✨ Funcionalidades

- **Productos**: crear, editar, ver detalle y desactivar. Cada producto tiene precio de compra, precio de venta, departamento, categoría, stock e imagen.
- **Clientes y trabajadores**: registro con tipo y número de documento, teléfono, correo y dirección (clientes) o cargo (trabajadores).
- **Ventas**: registro de ventas con varios productos, descuento automático del stock y opción de **anular** (devuelve el stock).
- **Dashboard**: KPIs (productos, clientes, trabajadores, ventas, ingresos y ticket promedio) y gráficas con Chart.js: ventas por día, productos por departamento, top 5 de productos más vendidos, ventas por trabajador y alertas de **stock bajo** (≤ 10 unidades).
- **Búsqueda global** de productos, clientes y trabajadores.
- **Historial** de desactivaciones (quién, cuándo y qué cambió).
- **Imágenes** de productos guardadas en local o en **Supabase Storage**.
- **Páginas de error amigables** (404, 500 y errores de negocio) y validación de formularios en el navegador.
- Diseño **responsive** con menú móvil.
 📏 Reglas de negocio

- El precio de venta no puede ser menor al costo de compra.
- No se puede vender más unidades de las que hay en stock (la fila se bloquea para evitar ventas simultáneas).
- No se pueden repetir clientes o trabajadores con el mismo documento o correo.
- Los registros no se borran: se **desactivan** y queda constancia en el historial.
- Las imágenes deben ser JPG, PNG o WEBP de máximo 2 MB.
 🧰 Tecnologías

| Capa | Herramientas |
|---|---|
| Backend | FastAPI, SQLModel (SQLAlchemy + Pydantic), Uvicorn |
| Frontend | Jinja2, Bulma, Font Awesome, Chart.js, JavaScript |
| Base de datos | SQLite (por defecto), MySQL o PostgreSQL |
| Almacenamiento | Carpeta local `images/` o Supabase Storage |

 📁 Estructura del proyecto

```
├── main.py                 # Punto de entrada: app, rutas y manejo de errores
├── templating.py           # Configuración de plantillas Jinja2
├── exceptions.py           # Errores de negocio (BusinessError)
├── web_utils.py            # Utilidades para formularios
├── models/                 # Modelos SQLModel (producto, persona, cliente, trabajador, venta)
├── enums/                  # Departamentos, tipos de documento y estados
├── routers/                # Rutas: productos, clientes, trabajadores, ventas y páginas generales
├── data/
│   ├── db/db_connection.py # Conexión a la base de datos
│   ├── db/operations/      # Operaciones CRUD y reportes
│   └── image_storage.py    # Subida y validación de imágenes
├── templates/              # Vistas HTML
├── static/                 # CSS y JS
├── requirements.txt
└── .env.example
```
 🚀 Instalación y ejecución

1. **Clonar el repositorio**
   ```bash
   git clone https://github.com/janca2008/proyect-software-development.git
   cd proyect-software-development
   ```

2. **Crear y activar un entorno virtual**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux / macOS
   source .venv/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   ```bash
   cp .env.example .env
   ```
   Si no se define `DATABASE_URL`, se usa SQLite en `dev.db` automáticamente.

5. **Ejecutar el servidor**
   ```bash
   uvicorn main:app --reload
   ```
   Abrir en el navegador: **http://127.0.0.1:8000**

> Las tablas se crean solas al iniciar la aplicación.

## ⚙️ Variables de entorno

| Variable | Descripción | Ejemplo |
|---|---|---|
| `DATABASE_URL` | URL de la base de datos (opcional) | `mysql://usuario:clave@host:puerto/bd` |
| `DB_SSL` | Activa TLS para MySQL (p. ej. Aiven) | `true` |
| `STORAGE_BACKEND` | Dónde guardar imágenes | `local` o `supabase` |
| `IMAGES_DIR` | Carpeta de imágenes locales (opcional) | `images` |
| `SUPABASE_URL` | URL del proyecto Supabase | `https://xxxx.supabase.co` |
| `SUPABASE_SERVICE_KEY` | Llave de servicio de Supabase | — |
| `SUPABASE_BUCKET` | Bucket donde se suben las imágenes | `products` |

## 🗺️ Rutas principales

| Ruta | Descripción |
|---|---|
| `/` | Dashboard con indicadores y gráficas |
| `/products/` | Listado, creación, detalle y edición de productos |
| `/customers/` | Gestión de clientes |
| `/workers/` | Gestión de trabajadores |
| `/sales/` | Registro, detalle y anulación de ventas |
| `/search?q=` | Búsqueda global |
| `/history` | Historial de desactivaciones |

## 👥 Autores

Proyecto desarrollado para el curso de Desarrollo de Software — Universidad Católica de Colombia.
