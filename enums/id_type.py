from enum import Enum

class IdType(str, Enum):
    CEDULA = "Cedula"
    PASAPORTE = "Pasaporte"
    NIT = "NIT"
    EXTRANJERIA = "Extranjeria"
