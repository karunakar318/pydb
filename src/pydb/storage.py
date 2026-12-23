from os import SEEK_END
from pathlib import Path

from pydb.errors import StorageError
from pydb.row import Row
from pydb.serialization import (
    ROW_SIZE,
    deserialize_row,
    serialize_row,
)


def _row_count_from_size(file_size: int) -> int:
    if file_size % ROW_SIZE != 0:
        raise StorageError(f"Invalid database file size: {file_size} bytes")

    return file_size // ROW_SIZE


class Storage:
    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)

        try:
            with self._path.open("ab"):
                pass
        except OSError as error:
            raise StorageError(f"Cannot open database file: {self._path}") from error

        self.row_count()

    def row_count(self) -> int:
        try:
            file_size = self._path.stat().st_size
        except OSError as error:
            raise StorageError(f"Cannot access database file: {self._path}") from error

        return _row_count_from_size(file_size)

    def append(self, row: Row) -> None:
        data = serialize_row(row)

        try:
            with self._path.open("r+b") as file:
                file_size = file.seek(0, SEEK_END)

                _row_count_from_size(file_size)

                written = file.write(data)

                if written != ROW_SIZE:
                    raise StorageError(
                        f"Incomplete write: {written} of {ROW_SIZE} bytes"
                    )

        except OSError as error:
            raise StorageError(
                f"Cannot append record to database: {self._path}"
            ) from error

    def read(self, row_index: int) -> Row:
        try:
            with self._path.open("rb") as file:
                file_size = file.seek(0, SEEK_END)
                count = _row_count_from_size(file_size)

                if not 0 <= row_index < count:
                    raise StorageError(f"Record index out of range: {row_index}")

                offset = row_index * ROW_SIZE

                file.seek(offset)

                data = file.read(ROW_SIZE)

                return deserialize_row(data)

        except OSError as error:
            raise StorageError(
                f"Cannot read record from database: {self._path}"
            ) from error

    def read_all(self) -> list[Row]:
        rows: list[Row] = []

        try:
            with self._path.open("rb") as file:
                file_size = file.seek(0, SEEK_END)
                count = _row_count_from_size(file_size)

                file.seek(0)

                for _ in range(count):
                    data = file.read(ROW_SIZE)

                    row = deserialize_row(data)

                    rows.append(row)

        except OSError as error:
            raise StorageError(f"Cannot read database file: {self._path}") from error

        return rows
