from fastapi import APIRouter, Request
from pydantic import ValidationError

from data.db.operations.customer_operation_db import read_active_customers_db
from data.db.operations.product_operation_db import read_active_products_db
from data.db.operations.sale_operation_db import (
    cancel_sale_db, create_sale_db, read_sale_db, read_sales_db)
from data.db.operations.worker_operation_db import read_active_workers_db
from exceptions import BusinessError
from models.sale import SaleBase
from templating import templates
from web_utils import go

router = APIRouter(include_in_schema=False)


def _form_ctx():
    return {"customers": read_active_customers_db(), "workers": read_active_workers_db(),
            "products": [p for p in read_active_products_db() if p.stock > 0], "active": "sales"}


@router.get("/")
def list_sales(request: Request, status: str = ""):
    return templates.TemplateResponse(request, "sales/list.html", {
        "title": "Ventas", "sales": read_sales_db(status or None), "status": status,
        "active": "sales"})


@router.get("/new")
def new_sale_form(request: Request):
    return templates.TemplateResponse(request, "sales/new_sale.html", {
        "title": "Nueva venta", "form": {}, "rows": [(None, 1)], "error": None, **_form_ctx()})


@router.post("/")
async def create_sale(request: Request):
    raw = await request.form()
    form = {"customer_id": raw.get("customer_id", ""), "worker_id": raw.get("worker_id", "")}
    pids, qtys = raw.getlist("product_id"), raw.getlist("quantity")
    rows = [(int(p) if str(p).isdigit() else None, int(q) if str(q).isdigit() else 1)
            for p, q in zip(pids, qtys)] or [(None, 1)]
    error = None
    try:
        items = [{"product_id": p, "quantity": q} for p, q in zip(pids, qtys)]
        sale = create_sale_db(SaleBase(customer_id=form["customer_id"],
                                       worker_id=form["worker_id"], items=items))
        return go(f"/sales/{sale.id}", f"Venta #{sale.id} registrada por " + f"${sale.total:,}".replace(",", "."))
    except ValidationError:
        error = "Selecciona cliente, trabajador y al menos un producto con cantidad mayor que cero"
    except BusinessError as exc:
        error = exc.message
    return templates.TemplateResponse(request, "sales/new_sale.html", {
        "title": "Nueva venta", "form": form, "rows": rows, "error": error, **_form_ctx()})


@router.get("/{sale_id}")
def sale_detail(request: Request, sale_id: int):
    sale = read_sale_db(sale_id)
    if sale is None:
        return go("/sales/", "Venta no encontrada")
    return templates.TemplateResponse(request, "sales/detail.html", {
        "title": f"Venta #{sale_id}", "sale": sale, "active": "sales"})


@router.post("/{sale_id}/cancel")
def cancel_sale(sale_id: int):
    try:
        if cancel_sale_db(sale_id) is None:
            return go("/sales/", "Venta no encontrada")
        return go(f"/sales/{sale_id}", "Venta anulada; el stock fue devuelto")
    except BusinessError as exc:
        return go(f"/sales/{sale_id}", exc.message)
