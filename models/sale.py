from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field as PField, NaiveDatetime
from sqlmodel import Field, SQLModel


class SaleID(SQLModel, table=True):
    __tablename__ = "sales"
    id: Optional[int] = Field(default=None, primary_key=True)
    date: NaiveDatetime = Field(default_factory=datetime.now)
    customer_id: int = Field(foreign_key="customers.id")
    worker_id: int = Field(foreign_key="workers.id")
    total: int = 0
    status: str = Field(default="completed", max_length=20)  # completed | cancelled


class SaleItemID(SQLModel, table=True):
    __tablename__ = "sale_items"
    id: Optional[int] = Field(default=None, primary_key=True)
    sale_id: int = Field(foreign_key="sales.id")
    product_id: int = Field(foreign_key="products.id")
    quantity: int
    unit_price: int  # precio al momento de la venta


class HistoryID(SQLModel, table=True):
    """Reemplaza los historial_*.csv: una fila por cada desactivación."""
    __tablename__ = "history"
    id: Optional[int] = Field(default=None, primary_key=True)
    date: NaiveDatetime = Field(default_factory=datetime.now)
    entity: str = Field(max_length=20)       # product | customer | worker
    entity_id: int
    name: str = Field(max_length=160)
    action: str = Field(max_length=30)
    old_status: str = Field(max_length=20)
    new_status: str = Field(max_length=20)


# ---- esquemas de entrada / salida (no son tablas) ----
class SaleItemIn(BaseModel):
    product_id: int = PField(gt=0)
    quantity: int = PField(gt=0, le=1000)


class SaleBase(BaseModel):
    customer_id: int = PField(gt=0)
    worker_id: int = PField(gt=0)
    items: list[SaleItemIn] = PField(min_length=1)


class SaleItemOut(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    unit_price: int
    subtotal: int


class SaleView(BaseModel):
    id: int
    date: datetime
    customer_id: int
    customer_name: str
    worker_id: int
    worker_name: str
    total: int
    status: str
    items: list[SaleItemOut]

