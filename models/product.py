from typing import Optional

from pydantic import model_validator
from sqlmodel import Field, SQLModel

from enums.departments import Department
from enums.status import Status


class ProductBase(SQLModel):
    name: str = Field(min_length=2, max_length=120)
    starting_price: int = Field(gt=0)
    finish_price: int = Field(gt=0)
    description: str = Field(min_length=5, max_length=1000)
    department: Department = Department.others
    category: str = Field(min_length=2, max_length=60)
    status: Status = Status.ACTIVE
    stock: int = Field(default=0, ge=0)
    image_url: Optional[str] = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def price_rule(self):
        # Regla de negocio: no se puede vender por debajo del costo.
        if self.finish_price < self.starting_price:
            raise ValueError("El precio de venta no puede ser menor al costo de compra")
        return self


class ProductID(ProductBase, table=True):
    __tablename__ = "products"
    id: Optional[int] = Field(default=None, primary_key=True)
