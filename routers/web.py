from fastapi import APIRouter, Request

from data.db.operations.customer_operation_db import read_customer_history_db, search_customers_db
from data.db.operations.product_operation_db import filter_products_db, read_product_history_db
from data.db.operations.report_operation_db import dashboard_db
from data.db.operations.worker_operation_db import read_worker_history_db, search_workers_db
from templating import templates

router = APIRouter(include_in_schema=False)


@router.get("/")
def index(request: Request):
    return templates.TemplateResponse(request, "index.html", {
        "title": "Dashboard", "d": dashboard_db(), "active": "home"})


@router.get("/search")
def global_search(request: Request, q: str = ""):
    q = q.strip()
    results = {"products": [], "customers": [], "workers": []}
    if q:
        results = {"products": filter_products_db(q=q), "customers": search_customers_db(q),
                   "workers": search_workers_db(q)}
    return templates.TemplateResponse(request, "search.html", {
        "title": f"Búsqueda: {q}", "q": q, "results": results, "active": ""})


@router.get("/history")
def history(request: Request):
    rows = ([{**h, "type": "Producto", "ref": h["product_id"]} for h in read_product_history_db()]
            + [{**h, "type": "Cliente", "ref": h["customer_id"]} for h in read_customer_history_db()]
            + [{**h, "type": "Trabajador", "ref": h["worker_id"]} for h in read_worker_history_db()])
    rows.sort(key=lambda r: r["date"], reverse=True)
    return templates.TemplateResponse(request, "history.html", {
        "title": "Historial", "rows": rows, "active": "history"})
