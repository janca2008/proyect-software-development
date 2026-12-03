from data.db.operations.customer_operation_db import (
    create_customer_db, delete_customer_db, read_any_customer_db, search_customers_db,
    update_customer_db)
from models.customer import CustomerBase
from routers.people_web import make_people_router

router = make_people_router(kind="customers", cfg=dict(
    singular="customer", label="Cliente", plural="Clientes", icon="fa-users",
    extra="address", extra_label="Dirección", schema=CustomerBase,
    search=search_customers_db, get=read_any_customer_db, create=create_customer_db,
    update=update_customer_db, delete=delete_customer_db))
