from fastapi import APIRouter, File, Form, Request, UploadFile
from pydantic import ValidationError

from data.db.operations.product_operation_db import (
    create_product_db, delete_product_db, filter_products_db, read_any_product_db,
    update_product_db)
from data.image_storage import save_image
from enums.status import Status
from exceptions import BusinessError
from models.product import ProductBase
from templating import templates
from web_utils import friendly_errors, go

router = APIRouter(include_in_schema=False)


def _form_from(p=None) -> dict:
    if p is None:
        return {"department": "others", "status": "active", "stock": 0}
    return {"name": p.name, "starting_price": p.starting_price, "finish_price": p.finish_price,
            "description": p.description, "department": p.department.value,
            "category": p.category, "status": p.status.value, "stock": p.stock,
            "image_url": p.image_url}


def _number(value: str):
    value = value.strip()
    return float(value) if value.replace(".", "", 1).isdigit() else None


@router.get("/")
def list_products(request: Request, q: str = "", department: str = "", status: str = "active",
                  min_price: str = "", max_price: str = ""):
    products = filter_products_db(
        q=q or None, department=department or None,
        status=Status(status) if status in ("active", "inactive") else None,
        min_finish_price=_number(min_price), max_finish_price=_number(max_price))
    filters = {"q": q, "department": department, "status": status,
               "min_price": min_price, "max_price": max_price}
    return templates.TemplateResponse(request, "products/list.html", {
        "title": "Productos", "products": products, "f": filters, "active": "products"})


@router.get("/new")
def new_product_form(request: Request):
    return templates.TemplateResponse(request, "products/new_product.html", {
        "title": "Nuevo producto", "form": _form_from(), "errors": {}, "item_id": None,
        "active": "products"})


def _save(request: Request, item_id: int | None, form: dict, image: UploadFile | None):
    errors = {}
    try:
        if image is not None and image.filename:
            form["image_url"] = save_image(image, "products")
        payload = {**form, "image_url": form.get("image_url") or None}
        product = ProductBase(**payload)  # validación del backend (Pydantic)
        saved = update_product_db(item_id, product) if item_id else create_product_db(product)
        if saved is None:
            return go("/products/", "Producto no encontrado")
        return go("/products/", f"Producto «{saved.name}» guardado correctamente")
    except ValidationError as exc:
        errors = friendly_errors(exc)
    except BusinessError as exc:
        errors = {exc.field or "__all__": exc.message}
    return templates.TemplateResponse(request, "products/new_product.html", {
        "title": "Editar producto" if item_id else "Nuevo producto", "form": form,
        "errors": errors, "item_id": item_id, "active": "products"})


@router.post("/")
def create_product(request: Request, name: str = Form(""), starting_price: str = Form(""),
                   finish_price: str = Form(""), description: str = Form(""),
                   department: str = Form("others"), category: str = Form(""),
                   status: str = Form("active"), stock: str = Form("0"),
                   image: UploadFile | None = File(None)):
    form = dict(name=name.strip(), starting_price=starting_price, finish_price=finish_price,
                description=description.strip(), department=department,
                category=category.strip(), status=status, stock=stock)
    return _save(request, None, form, image)


@router.get("/{product_id}")
def product_detail(request: Request, product_id: int):
    product = read_any_product_db(product_id)
    if product is None:
        return go("/products/", "Producto no encontrado")
    return templates.TemplateResponse(request, "products/detail.html", {
        "title": product.name, "product": product, "active": "products"})


@router.get("/{product_id}/edit")
def edit_product_form(request: Request, product_id: int):
    product = read_any_product_db(product_id)
    if product is None:
        return go("/products/", "Producto no encontrado")
    return templates.TemplateResponse(request, "products/new_product.html", {
        "title": "Editar producto", "form": _form_from(product), "errors": {},
        "item_id": product_id, "active": "products"})


@router.post("/{product_id}/edit")
def update_product(request: Request, product_id: int, name: str = Form(""),
                   starting_price: str = Form(""), finish_price: str = Form(""),
                   description: str = Form(""), department: str = Form("others"),
                   category: str = Form(""), status: str = Form("active"),
                   stock: str = Form("0"), image_url: str = Form(""),
                   image: UploadFile | None = File(None)):
    form = dict(name=name.strip(), starting_price=starting_price, finish_price=finish_price,
                description=description.strip(), department=department,
                category=category.strip(), status=status, stock=stock, image_url=image_url)
    return _save(request, product_id, form, image)


@router.post("/{product_id}/deactivate")
def deactivate_product(product_id: int):
    product = delete_product_db(product_id)
    return go("/products/", f"Producto «{product.name}» desactivado" if product else "Producto no encontrado")
