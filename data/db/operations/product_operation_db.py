from sqlmodel import or_, select

from data.db.db_connection import new_session
from enums.status import Status
from models.product import ProductBase, ProductID
from models.sale import HistoryID


def create_product_db(new_product: ProductBase):
    with new_session() as db:
        product = ProductID.model_validate(new_product)
        db.add(product)
        db.commit()
        db.refresh(product)
        return product


def read_all_products_db():
    with new_session() as db:
        return list(db.exec(select(ProductID).order_by(ProductID.id)).all())


def read_active_products_db():
    return [p for p in read_all_products_db() if p.status == Status.ACTIVE]


def read_any_product_db(product_id: int):
    with new_session() as db:
        return db.get(ProductID, product_id)


def read_one_product_db(product_id: int):
    p = read_any_product_db(product_id)
    return p if p and p.status == Status.ACTIVE else None


def filter_products_db(
    name: str | None = None,
    description: str | None = None,
    department: str | None = None,
    category: str | None = None,
    status: Status | None = None,
    min_starting_price: float | None = None,
    max_starting_price: float | None = None,
    min_finish_price: float | None = None,
    max_finish_price: float | None = None,
    q: str | None = None,
):
    """Filtros combinables (todos opcionales). `q` busca en nombre, descripción y categoría."""
    P = ProductID
    stmt = select(P).order_by(P.id)
    if name:
        stmt = stmt.where(P.name.like(f"%{name}%"))
    if description:
        stmt = stmt.where(P.description.like(f"%{description}%"))
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(P.name.like(like), P.description.like(like), P.category.like(like)))
    if department:
        stmt = stmt.where(P.department == department)
    if category:
        stmt = stmt.where(P.category.like(f"%{category}%"))
    if status is not None:
        stmt = stmt.where(P.status == status)
    if min_starting_price is not None:
        stmt = stmt.where(P.starting_price >= min_starting_price)
    if max_starting_price is not None:
        stmt = stmt.where(P.starting_price <= max_starting_price)
    if min_finish_price is not None:
        stmt = stmt.where(P.finish_price >= min_finish_price)
    if max_finish_price is not None:
        stmt = stmt.where(P.finish_price <= max_finish_price)
    with new_session() as db:
        return list(db.exec(stmt).all())


def read_product_history_db():
    with new_session() as db:
        rows = db.exec(select(HistoryID).where(HistoryID.entity == "product")
                       .order_by(HistoryID.date.desc())).all()
        return [{"date": r.date.isoformat(timespec="seconds"), "product_id": r.entity_id,
                 "name": r.name, "action": r.action,
                 "old_status": r.old_status, "new_status": r.new_status} for r in rows]


def update_product_db(product_id: int, data: ProductBase):
    with new_session() as db:
        product = db.get(ProductID, product_id)
        if product is None:
            return None
        for key, value in data.model_dump().items():
            setattr(product, key, value)
        db.add(product)
        db.commit()
        db.refresh(product)
        return product


def delete_product_db(product_id: int):
    """Borrado lógico con registro en historial."""
    with new_session() as db:
        product = db.get(ProductID, product_id)
        if product is None:
            return None
        if product.status == Status.INACTIVE:
            return product
        old = product.status.value
        product.status = Status.INACTIVE
        db.add(product)
        db.add(HistoryID(entity="product", entity_id=product.id, name=product.name,
                         action="deactivated", old_status=old, new_status="inactive"))
        db.commit()
        db.refresh(product)
        return product
