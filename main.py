from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from data.db.db_connection import create_db_tables
from data.image_storage import IMAGES_DIR, IMAGES_URL
from routers import customer, product, sale, web, worker
from templating import BASE_DIR


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_tables()  # crea las tablas si no existen (SQLite local o MySQL/PostgreSQL en Aiven)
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
