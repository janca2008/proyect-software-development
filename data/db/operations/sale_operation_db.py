from sqlmodel import select

from data.db.db_connection import new_session
from enums.status import Status
from exceptions import BusinessError
from models.customer import CustomerID
from models.product import ProductID
from models.sale import SaleBase, SaleID, SaleItemID, SaleItemOut, SaleView
from models.worker import WorkerID

MAX_SALE_TOTAL = 2_000_000_000  # límite de una columna INTEGER


def _views(db, sales: list[SaleID]) -> list[SaleView]:
    if not sales:
        return []
    ids = [s.id for s in sales]
    customers = {c.id: c for c in db.exec(select(CustomerID).where(CustomerID.id.in_({s.customer_id for s in sales})))}
    workers = {w.id: w for w in db.exec(select(WorkerID).where(WorkerID.id.in_({s.worker_id for s in sales})))}
    rows = db.exec(select(SaleItemID, ProductID.name)
                   .join(ProductID, ProductID.id == SaleItemID.product_id)
                   .where(SaleItemID.sale_id.in_(ids)).order_by(SaleItemID.id)).all()
    items: dict[int, list[SaleItemOut]] = {}
    for it, pname in rows:
        items.setdefault(it.sale_id, []).append(SaleItemOut(
            product_id=it.product_id, product_name=pname, quantity=it.quantity,
            unit_price=it.unit_price, subtotal=it.quantity * it.unit_price))
    return [SaleView(
        id=s.id, date=s.date, customer_id=s.customer_id,
        customer_name=f"{customers[s.customer_id].first_name} {customers[s.customer_id].last_name}",
        worker_id=s.worker_id,
        worker_name=f"{workers[s.worker_id].first_name} {workers[s.worker_id].last_name}",
        total=s.total, status=s.status, items=items.get(s.id, [])) for s in sales]


def create_sale_db(data: SaleBase) -> SaleView:
    with new_session() as db:
        customer = db.get(CustomerID, data.customer_id)
        if customer is None or customer.status != Status.ACTIVE:
            raise BusinessError("El cliente no existe o está inactivo", 400, "customer_id")
        worker = db.get(WorkerID, data.worker_id)
        if worker is None or worker.status != Status.ACTIVE:
            raise BusinessError("El trabajador no existe o está inactivo", 400, "worker_id")

        qty: dict[int, int] = {}
        for it in data.items:  # regla 5
            qty[it.product_id] = qty.get(it.product_id, 0) + it.quantity

        sale = SaleID(customer_id=customer.id, worker_id=worker.id, total=0)
        db.add(sale)
        db.flush()  # obtiene sale.id
        total = 0
        for pid, q in qty.items():
            # with_for_update: bloquea la fila para que dos ventas simultáneas no pasen del stock
            product = db.get(ProductID, pid, with_for_update=True)
            if product is None or product.status != Status.ACTIVE:
                db.rollback()
                raise BusinessError(f"El producto {pid} no existe o está inactivo", 400, "items")
            if q > product.stock:
                db.rollback()
                raise BusinessError(
                    f"Stock insuficiente de «{product.name}»: hay {product.stock}, se piden {q}", 409, "items")
            product.stock -= q  # regla 4
            db.add(product)
            db.add(SaleItemID(sale_id=sale.id, product_id=pid, quantity=q, unit_price=product.finish_price))
            total += q * product.finish_price
        if total > MAX_SALE_TOTAL:
            db.rollback()
            raise BusinessError("El total de la venta es demasiado alto; divídela en varias ventas", 400, "items")
        sale.total = total
        db.add(sale)
        db.commit()
        db.refresh(sale)
        return _views(db, [sale])[0]


def read_sales_db(status: str | None = None, customer_id: int | None = None,
                  worker_id: int | None = None) -> list[SaleView]:
    stmt = select(SaleID).order_by(SaleID.date.desc(), SaleID.id.desc())
    if status:
        stmt = stmt.where(SaleID.status == status)
    if customer_id:
        stmt = stmt.where(SaleID.customer_id == customer_id)
    if worker_id:
        stmt = stmt.where(SaleID.worker_id == worker_id)
    with new_session() as db:
        return _views(db, list(db.exec(stmt).all()))


def read_sale_db(sale_id: int) -> SaleView | None:
    with new_session() as db:
        sale = db.get(SaleID, sale_id)
        return _views(db, [sale])[0] if sale else None


def cancel_sale_db(sale_id: int) -> SaleView | None:
    with new_session() as db:
        sale = db.get(SaleID, sale_id)
        if sale is None:
            return None
        if sale.status == "cancelled":
            raise BusinessError("La venta ya estaba anulada", 409)
        for it in db.exec(select(SaleItemID).where(SaleItemID.sale_id == sale_id)).all():
            product = db.get(ProductID, it.product_id, with_for_update=True)
            if product is not None:
                product.stock += it.quantity  # devuelve el stock
                db.add(product)
        sale.status = "cancelled"
        db.add(sale)
        db.commit()
        return _views(db, [sale])[0]