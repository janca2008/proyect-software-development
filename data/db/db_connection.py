import os

from dotenv import load_dotenv
from sqlmodel import Session, SQLModel, create_engine

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

# Sin DATABASE_URL se usa SQLite en la carpeta del proyecto (no depende de desde dónde se arranque)
DATABASE_URL = (os.getenv("DATABASE_URL") or "").strip() or f"sqlite:///{(BASE_DIR / 'dev.db').as_posix()}"

# Algunos proveedores entregan URLs cortas: se ajustan al driver instalado.
if DATABASE_URL.startswith("mysql://"):
    DATABASE_URL = DATABASE_URL.replace("mysql://", "mysql+pymysql://", 1)
elif DATABASE_URL.startswith(("postgres://", "postgresql://")):
    DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL.split("://", 1)[1]

connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False
elif DATABASE_URL.startswith("mysql") and os.getenv("DB_SSL", "").lower() in ("1", "true", "yes"):
    connect_args["ssl"] = {"ssl_disabled": False}  # proveedores que exigen TLS (Aiven)

engine = create_engine(DATABASE_URL, pool_pre_ping=True, pool_recycle=280, connect_args=connect_args)


def create_db_tables():
    import models.customer, models.product, models.sale, models.worker  # noqa: F401
    SQLModel.metadata.create_all(engine)


def new_session() -> Session:
    # expire_on_commit=False: los objetos siguen siendo legibles tras cerrar la sesión
    return Session(engine, expire_on_commit=False)


def get_session():
    with Session(engine) as session:
        yield session
