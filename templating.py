from pathlib import Path

from fastapi.templating import Jinja2Templates

from enums.departments import Department
from enums.id_type import IdType
from enums.status import Status

BASE_DIR = Path(__file__).resolve().parent

templates = Jinja2Templates(directory=BASE_DIR / "templates")

DEPT_ES = {
    Department.restroom.value: "Aseo / baño",
    Department.grains.value: "Granos",
    Department.liquors.value: "Licores",
    Department.disposables.value: "Desechables",
    Department.diapers.value: "Pañales",
    Department.dairy.value: "Lácteos",
    Department.drinks.value: "Bebidas",
    Department.others.value: "Otros",
}


def cop(value) -> str:
    """Formatea un número como pesos colombianos: 12500 -> $12.500"""
    try:
        return "$" + f"{int(round(float(value))):,}".replace(",", ".")
    except (TypeError, ValueError):
        return "$0"


templates.env.filters["cop"] = cop
templates.env.globals.update({
    "app_name": "Mi Tienda",
    "DEPT_ES": DEPT_ES,
    "DEPT_OPTIONS": [(d.value, DEPT_ES[d.value]) for d in Department],
    "STATUS_OPTIONS": [(Status.ACTIVE.value, "Activo"), (Status.INACTIVE.value, "Inactivo")],
    "ID_OPTIONS": [(t.value, t.value) for t in IdType],
})
