from typing import Optional

from sqlalchemy import UniqueConstraint
from sqlmodel import Field

from models.person import PersonBase


class WorkerBase(PersonBase):
    position: str = Field(min_length=3, max_length=80)


class WorkerID(WorkerBase, table=True):
    __tablename__ = "workers"
    __table_args__ = (
        UniqueConstraint("email", name="uq_worker_email"),
        UniqueConstraint("id_type", "id_number", name="uq_worker_doc"),
    )
    id: Optional[int] = Field(default=None, primary_key=True)
