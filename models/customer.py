from typing import Optional

from sqlalchemy import UniqueConstraint
from sqlmodel import Field

from models.person import PersonBase


class CustomerBase(PersonBase):
    address: str = Field(min_length=5, max_length=160)


class CustomerID(CustomerBase, table=True):
    __tablename__ = "customers"
    __table_args__ = (
        UniqueConstraint("email", name="uq_customer_email"),
        UniqueConstraint("id_type", "id_number", name="uq_customer_doc"),
    )
    id: Optional[int] = Field(default=None, primary_key=True)
