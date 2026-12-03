from datetime import datetime, timedelta

from sqlalchemy import func
from sqlmodel import select

from data.db.db_connection import new_session
from enums.status import Status
from models.customer import CustomerID
from models.product import ProductID
from models.sale import SaleID, SaleItemID
from models.worker import WorkerID


def dashboard_db(days: int = 30) -> dict:
    since = datetime.now() - timedelta(days=days)
    with new_session() as db:
        def count(model):
            return db.exec(select(func.count()).select_from(model).where(model.status == Status.ACTIVE)).one()

        done = SaleID.status == "completed"
        revenue = db.exec(select(func.coalesce(func.sum(SaleID.total), 0)).where(done)).one() or 0
        n_sales = db.exec(select(func.count()).select_from(SaleID).where(done)).one()
        by_dept = db.exec(select(ProductID.department, func.count())
                          .where(ProductID.status == Status.ACTIVE).group_by(ProductID.department)).all()
        day = func.date(SaleID.date)
        per_day = db.exec(select(day, func.sum(SaleID.total)).where(done, SaleID.date >= since)
                          .group_by(day).order_by(day)).all()
        top = db.exec(select(ProductID.name, func.sum(SaleItemID.quantity))
                      .join(SaleItemID, SaleItemID.product_id == ProductID.id)
                      .join(SaleID, SaleID.id == SaleItemID.sale_id).where(done)
                      .group_by(ProductID.id, ProductID.name)
                      .order_by(func.sum(SaleItemID.quantity).desc()).limit(5)).all()
        by_worker = db.exec(select(WorkerID.first_name, func.sum(SaleID.total))
                            .join(SaleID, SaleID.worker_id == WorkerID.id).where(done)
                            .group_by(WorkerID.id, WorkerID.first_name)
                            .order_by(func.sum(SaleID.total).desc())).all()
        low = db.exec(select(ProductID.id, ProductID.name, ProductID.stock)
                      .where(ProductID.status == Status.ACTIVE, ProductID.stock <= 10)
                      .order_by(ProductID.stock)).all()
        return {
            "kpis": {
                "products": count(ProductID), "customers": count(CustomerID),
                "workers": count(WorkerID), "sales": n_sales, "revenue": int(revenue),
                "avg_ticket": int(revenue / n_sales) if n_sales else 0,
            },
            "by_department": [{"label": getattr(d, "value", d), "value": n} for d, n in by_dept],
            "sales_per_day": [{"label": str(d), "value": int(t)} for d, t in per_day],
            "top_products": [{"label": n, "value": int(q)} for n, q in top],
            "by_worker": [{"label": n, "value": int(t)} for n, t in by_worker],
            "low_stock": [{"id": i, "name": n, "stock": s} for i, n, s in low],
        }
