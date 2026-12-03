from sqlalchemy.exc import IntegrityError
from sqlmodel import or_, select

from data.db.db_connection import new_session
from enums.status import Status
from exceptions import BusinessError
from models.sale import HistoryID


class PeopleOperations:
    def __init__(self, table, entity: str, label: str, extra_field: str):
        self.table, self.entity, self.label, self.extra_field = table, entity, label, extra_field

    # ---- reglas de negocio ----
    def _check_unique(self, db, data, own_id=None):
        t = self.table
        dup_doc = db.exec(select(t).where(t.id_type == data.id_type, t.id_number == data.id_number)).first()
        if dup_doc and dup_doc.id != own_id:
            raise BusinessError(f"Ya existe un {self.label} con ese tipo y número de documento", 409, "id_number")
        dup_mail = db.exec(select(t).where(t.email == data.email)).first()
        if dup_mail and dup_mail.id != own_id:
            raise BusinessError(f"Ya existe un {self.label} con ese correo", 409, "email")

    # ---- lecturas ----
    def read_all(self):
        with new_session() as db:
            return list(db.exec(select(self.table).order_by(self.table.id)).all())

    def read_active(self):
        return [p for p in self.read_all() if p.status == Status.ACTIVE]

    def read_any(self, item_id: int):
        with new_session() as db:
            return db.get(self.table, item_id)

    def read_one(self, item_id: int):
        item = self.read_any(item_id)
        return item if item and item.status == Status.ACTIVE else None

    def search(self, q: str | None = None, status: Status | None = None):
        """Busca por nombre, documento, correo, teléfono o el campo propio (dirección / cargo)."""
        t = self.table
        stmt = select(t).order_by(t.id)
        if q:
            like = f"%{q}%"
            cols = [t.first_name, t.last_name, t.id_number, t.email, t.phone_number,
                    getattr(t, self.extra_field)]
            stmt = stmt.where(or_(*[c.like(like) for c in cols]))
        if status:
            stmt = stmt.where(t.status == status)
        with new_session() as db:
            return list(db.exec(stmt).all())

    def read_history(self):
        key = f"{self.entity}_id"
        with new_session() as db:
            rows = db.exec(select(HistoryID).where(HistoryID.entity == self.entity)
                           .order_by(HistoryID.date.desc())).all()
            return [{"date": r.date.isoformat(timespec="seconds"), key: r.entity_id,
                     "name": r.name, "action": r.action,
                     "old_status": r.old_status, "new_status": r.new_status} for r in rows]

    # ---- escrituras ----
    def create(self, data):
        with new_session() as db:
            self._check_unique(db, data)
            row = self.table.model_validate(data)
            db.add(row)
            try:
                db.commit()
            except IntegrityError:
                db.rollback()
                raise BusinessError("Datos duplicados", 409)
            db.refresh(row)
            return row

    def update(self, item_id: int, data):
        with new_session() as db:
            row = db.get(self.table, item_id)
            if row is None:
                return None
            self._check_unique(db, data, own_id=item_id)
            for key, value in data.model_dump().items():
                setattr(row, key, value)
            db.add(row)
            try:
                db.commit()
            except IntegrityError:
                db.rollback()
                raise BusinessError("Datos duplicados", 409)
            db.refresh(row)
            return row

    def delete(self, item_id: int):
        """Borrado lógico: pasa a 'inactive' y deja registro en el historial."""
        with new_session() as db:
            row = db.get(self.table, item_id)
            if row is None:
                return None
            if row.status == Status.INACTIVE:
                return row
            old = row.status.value
            row.status = Status.INACTIVE
            db.add(row)
            db.add(HistoryID(entity=self.entity, entity_id=row.id,
                             name=f"{row.first_name} {row.last_name}",
                             action="deactivated", old_status=old, new_status="inactive"))
            db.commit()
            db.refresh(row)
            return row
