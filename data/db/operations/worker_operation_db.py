from data.db.operations.people_operation_db import PeopleOperations
from models.worker import WorkerID

_ops = PeopleOperations(WorkerID, "worker", "trabajador", "position")

create_worker_db = _ops.create
read_all_workers_db = _ops.read_all
read_active_workers_db = _ops.read_active
read_one_worker_db = _ops.read_one
read_any_worker_db = _ops.read_any
search_workers_db = _ops.search
update_worker_db = _ops.update
delete_worker_db = _ops.delete
read_worker_history_db = _ops.read_history
