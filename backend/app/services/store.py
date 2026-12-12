"""In-memory AuditStore with bounded capacity (Owner: Arya)."""

from collections import OrderedDict
from threading import Lock

from app.schemas.audit import AuditResponse


class AuditStore:
    """Thread-safe bounded in-memory repository for completed AuditResponse reports."""

    def __init__(self, max_items: int = 500) -> None:
        self._max_items = max(1, max_items)
        self._items: OrderedDict[str, AuditResponse] = OrderedDict()
        self._lock = Lock()

    def save(self, audit: AuditResponse) -> None:
        with self._lock:
            if audit.audit_id in self._items:
                self._items.move_to_end(audit.audit_id)
            self._items[audit.audit_id] = audit
            while len(self._items) > self._max_items:
                self._items.popitem(last=False)

    def get(self, audit_id: str) -> AuditResponse | None:
        with self._lock:
            item = self._items.get(audit_id)
            if item is not None:
                self._items.move_to_end(audit_id)
            return item

    def count(self) -> int:
        with self._lock:
            return len(self._items)
