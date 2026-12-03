import re

from pydantic import field_validator
from sqlmodel import Field, SQLModel

from enums.id_type import IdType
from enums.status import Status

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


class PersonBase(SQLModel):
    first_name: str = Field(min_length=2, max_length=60)
    last_name: str = Field(min_length=2, max_length=60)
    id_type: IdType
    id_number: str = Field(max_length=20)
    phone_number: str = Field(max_length=20)
    email: str = Field(max_length=120)
    status: Status = Status.ACTIVE

    @field_validator("id_number")
    @classmethod
    def check_id_number(cls, v: str):
        if not re.fullmatch(r"[A-Za-z0-9\-]{5,20}", v):
            raise ValueError("Entre 5 y 20 caracteres (letras, números o guion)")
        return v

    @field_validator("phone_number")
    @classmethod
    def check_phone(cls, v: str):
        if not re.fullmatch(r"\+?\d{7,15}", v):
            raise ValueError("Solo dígitos (7 a 15); puede empezar con +")
        return v

    @field_validator("email")
    @classmethod
    def check_email(cls, v: str):
        v = v.strip().lower()
        if not EMAIL_RE.match(v):
            raise ValueError("Escribe un correo válido, ej: nombre@correo.com")
        return v
