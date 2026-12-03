import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from data.db.db_connection import DATABASE_URL, create_db_tables
from data.image_storage import IMAGES_DIR, IMAGES_URL
from exceptions import BusinessError
from routers import customer, product, sale, web, worker
from templating import BASE_DIR, templates

log = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        create_db_tables()  # crea las tablas si no existen (SQLite local o MySQL/PostgreSQL en Aiven)
    except Exception as exc:
        db = DATABASE_URL.split("@")[-1]  # sin usuario ni contraseña
        log.error("No se pudo conectar a la base de datos (%s): %s\n"
                  "Revisa DATABASE_URL en el archivo .env o bórrala para usar SQLite local.", db, exc)
        raise
    yield


app = FastAPI(lifespan=lifespan, title="Mi Tienda")

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.mount(IMAGES_URL, StaticFiles(directory=IMAGES_DIR), name="images")

# Los prefijos deben coincidir con los enlaces de las plantillas (/products/, /customers/, ...)
app.include_router(router=product.router, prefix="/products", tags=["products"])
app.include_router(router=customer.router, prefix="/customers", tags=["customers"])
app.include_router(router=worker.router, prefix="/workers", tags=["workers"])
app.include_router(router=sale.router, prefix="/sales", tags=["sales"])
app.include_router(router=web.router, tags=["web"])


def _error_page(request: Request, status: int, message: str):
    try:
        return templates.TemplateResponse(request, "error.html", {
            "title": "Error", "status": status, "message": message, "active": ""}, status_code=status)
    except Exception:  # si hasta la plantilla falla, al menos una respuesta legible
        return HTMLResponse(f"<h1>Error {status}</h1><p>{message}</p><a href='/'>Volver al inicio</a>",
                            status_code=status)


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return _error_page(request, 404, "La página que buscas no existe.")
    return _error_page(request, exc.status_code, str(exc.detail))


@app.exception_handler(RequestValidationError)
async def bad_request(request: Request, exc: RequestValidationError):
    # p. ej. /products/abc: el id no es un número
    return _error_page(request, 404, "La página que buscas no existe.")


@app.exception_handler(BusinessError)
async def business_error(request: Request, exc: BusinessError):
    return _error_page(request, exc.status_code, exc.message)


@app.exception_handler(Exception)
async def unexpected_error(request: Request, exc: Exception):
    # El servidor sigue funcionando: se registra el error y se muestra una página amable.
    log.exception("Error inesperado en %s %s", request.method, request.url.path)
    return _error_page(request, 500, "Ocurrió un error inesperado. Intenta de nuevo; "
                                     "si se repite, revisa la consola del servidor.")
