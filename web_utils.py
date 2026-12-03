from urllib.parse import urlencode

from fastapi.responses import RedirectResponse
from pydantic import ValidationError


def go(url: str, message: str | None = None) -> RedirectResponse:
    """Redirige (303, patrón Post/Redirect/Get) mostrando un mensaje en base.html (?ok=...)."""
    if message:
        url += ("&" if "?" in url else "?") + urlencode({"ok": message})
    return RedirectResponse(url, status_code=303)


_MESSAGES = {
    "missing": "Este campo es obligatorio",
    "string_too_short": "Mínimo {min_length} caracteres",
    "string_too_long": "Máximo {max_length} caracteres",
    "int_parsing": "Debe ser un número entero",
    "int_from_float": "Debe ser un número entero",
    "greater_than": "Debe ser mayor que {gt}",
    "greater_than_equal": "Debe ser mayor o igual a {ge}",
    "less_than_equal": "Debe ser menor o igual a {le}",
    "enum": "Selecciona una opción válida",
}


def friendly_errors(exc: ValidationError) -> dict[str, str]:
    """Convierte los errores de Pydantic en {campo: mensaje en español} para las plantillas."""
    errors: dict[str, str] = {}
    for err in exc.errors():
        field = str(err["loc"][0]) if err.get("loc") else "__all__"
        template = _MESSAGES.get(err["type"])
        if template:
            try:
                msg = template.format(**(err.get("ctx") or {}))
            except (KeyError, IndexError):
                msg = template
        else:
            msg = err["msg"].removeprefix("Value error, ")
        errors.setdefault(field, msg)
    return errors
