from fastapi import APIRouter, Request
from pydantic import ValidationError

from enums.status import Status
from exceptions import BusinessError
from templating import templates
from web_utils import friendly_errors, go

BASE_FIELDS = ["first_name", "last_name", "id_type", "id_number", "phone_number", "email", "status"]


def make_people_router(*, kind: str, cfg: dict) -> APIRouter:
    """kind: 'customers' | 'workers'. cfg: etiquetas y funciones de la capa de datos."""
    router = APIRouter(include_in_schema=False)
    base = f"/{kind}/"
    extra = cfg["extra"]

    def ctx(request, title, form, errors, item_id):
        return templates.TemplateResponse(request, f"{kind}/new_{cfg['singular']}.html", {
            "title": title, "form": form, "errors": errors, "item_id": item_id,
            "cfg": cfg, "kind": kind, "active": kind})

    def form_from(p=None):
        if p is None:
            return {"id_type": "Cedula", "status": "active"}
        data = {k: getattr(p, k) for k in BASE_FIELDS + [extra]}
        data["id_type"], data["status"] = p.id_type.value, p.status.value
        return data

    async def read_form(request: Request):
        raw = await request.form()
        form = {k: str(raw.get(k, "")).strip() for k in BASE_FIELDS + [extra]}
        form["status"] = form["status"] or "active"
        return form

    def save(request, item_id, form):
        try:
            data = cfg["schema"](**form)  # validación del backend
            saved = cfg["update"](item_id, data) if item_id else cfg["create"](data)
            if saved is None:
                return go(base, f"{cfg['label']} no encontrado")
            return go(base, f"{cfg['label']} «{saved.first_name} {saved.last_name}» guardado correctamente")
        except ValidationError as exc:
            errors = friendly_errors(exc)
        except BusinessError as exc:
            errors = {exc.field or "__all__": exc.message}
        return ctx(request, f"Editar {cfg['label'].lower()}" if item_id else f"Nuevo {cfg['label'].lower()}",
                   form, errors, item_id)

    @router.get("/")
    def list_people(request: Request, q: str = "", status: str = "active"):
        st = Status(status) if status in ("active", "inactive") else None
        return templates.TemplateResponse(request, f"{kind}/list.html", {
            "title": cfg["plural"], "items": cfg["search"](q or None, st), "q": q,
            "status": status, "cfg": cfg, "kind": kind, "active": kind})

    @router.get("/new")
    def new_form(request: Request):
        return ctx(request, f"Nuevo {cfg['label'].lower()}", form_from(), {}, None)

    @router.post("/")
    async def create(request: Request):
        return save(request, None, await read_form(request))

    @router.get("/{item_id}/edit")
    def edit_form(request: Request, item_id: int):
        item = cfg["get"](item_id)
        if item is None:
            return go(base, f"{cfg['label']} no encontrado")
        return ctx(request, f"Editar {cfg['label'].lower()}", form_from(item), {}, item_id)

    @router.post("/{item_id}/edit")
    async def update(request: Request, item_id: int):
        return save(request, item_id, await read_form(request))

    @router.post("/{item_id}/deactivate")
    def deactivate(item_id: int):
        item = cfg["delete"](item_id)
        return go(base, f"{cfg['label']} desactivado" if item else f"{cfg['label']} no encontrado")

    return router
