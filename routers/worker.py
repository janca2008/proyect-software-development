from data.db.operations.worker_operation_db import (
    create_worker_db, delete_worker_db, read_any_worker_db, search_workers_db,
    update_worker_db)
from models.worker import WorkerBase
from routers.people_web import make_people_router

router = make_people_router(kind="workers", cfg=dict(
    singular="worker", label="Trabajador", plural="Trabajadores", icon="fa-id-badge",
    extra="position", extra_label="Cargo", schema=WorkerBase,
    search=search_workers_db, get=read_any_worker_db, create=create_worker_db,
    update=update_worker_db, delete=delete_worker_db))
    