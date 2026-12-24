from pydb.errors import DuplicateIDError, StorageError
from pydb.row import Row
from pydb.storage import Storage


class Table:
    def __init__(self, storage: Storage | None = None) -> None:
        self._storage = storage
        self._rows: list[Row] = []
        self._storage_failed = False

        if self._storage is not None:
            for row in self._storage.read_all():
                self._check_duplicate(row)
                self._rows.append(row)

    def _check_duplicate(self, row: Row) -> None:
        for existing_row in self._rows:
            if existing_row.user_id == row.user_id:
                raise DuplicateIDError(f"ID {row.user_id} already exists")

    def _ensure_available(self) -> None:
        if self._storage_failed:
            raise StorageError(
                "Table unavailable after storage failure. Reopen the database."
            )

    def insert(self, row: Row) -> None:
        self._ensure_available()
        self._check_duplicate(row)

        if self._storage is not None:
            try:
                self._storage.append(row)
            except StorageError:
                self._storage_failed = True
                raise

        self._rows.append(row)

    def select_all(self) -> list[Row]:
        self._ensure_available()
        return self._rows.copy()
