from pydb.errors import DuplicateIDError
from pydb.row import Row


class Table:
    def __init__(self) -> None:
        self._rows: list[Row] = []

    def insert(self, row: Row) -> None:
        for existing_row in self._rows:
            if existing_row.user_id == row.user_id:
                raise DuplicateIDError(f"ID {row.user_id} already exists")

        self._rows.append(row)

    def select_all(self) -> list[Row]:
        return self._rows.copy()
