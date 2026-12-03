from data.db.operations.people_operation_db import PeopleOperations
from models.customer import CustomerID

_ops = PeopleOperations(CustomerID, "customer", "cliente", "address")

create_customer_db = _ops.create
read_all_customers_db = _ops.read_all
read_active_customers_db = _ops.read_active
read_one_customer_db = _ops.read_one      # solo activos
read_any_customer_db = _ops.read_any      # cualquier estado
search_customers_db = _ops.search
update_customer_db = _ops.update
delete_customer_db = _ops.delete          # borrado lógico
read_customer_history_db = _ops.read_history
