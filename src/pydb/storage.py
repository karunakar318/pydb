from pathlib import Path

from pydb.cursor import Cursor
from pydb.errors import CursorError, PageError, PagerError, StorageError
from pydb.page import Page
from pydb.pager import Pager
from pydb.row import Row


class Storage:
    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)

        try:
            self._pager = Pager(self._path)

        except PagerError as error:
            raise StorageError(
                f"Cannot open database file: {self._path}: {error}"
            ) from error

    def row_count(self) -> int:
        try:
            count = 0

            for page_number in range(self._pager.page_count()):
                page = self._pager.read_page(page_number)

                count += page.row_count

            return count

        except PagerError as error:
            raise StorageError(
                f"Cannot access database file: {self._path}: {error}"
            ) from error

    def append(self, row: Row) -> None:
        try:
            page_count = self._pager.page_count()

            if page_count > 0:
                page_number = page_count - 1

                page = self._pager.read_page(page_number)

                if not page.is_full:
                    page.append_row(row)

                    self._pager.write_page(page_number, page)

                    return

            page = Page()

            page.append_row(row)

            page_number = self._pager.allocate_page()

            self._pager.write_page(page_number, page)

        except (PagerError, PageError) as error:
            raise StorageError(
                f"Cannot append record to database: {self._path}: {error}"
            ) from error

    def read(self, row_index: int) -> Row:
        if type(row_index) is not int:
            raise StorageError("Record index must be an integer")

        if row_index < 0:
            raise StorageError(f"Record index out of range: {row_index}")

        try:
            remaining = row_index

            for page_number in range(self._pager.page_count()):
                page = self._pager.read_page(page_number)

                if remaining < page.row_count:
                    return page.read_row(remaining)

                remaining -= page.row_count

        except (PagerError, PageError) as error:
            raise StorageError(
                f"Cannot read record from database: {self._path}: {error}"
            ) from error

        raise StorageError(f"Record index out of range: {row_index}")

    def read_all(self) -> list[Row]:
        rows: list[Row] = []

        try:
            cursor = Cursor(self._pager)

            while not cursor.at_end:
                rows.append(cursor.read_row())

                cursor.advance()

        except (PagerError, PageError, CursorError) as error:
            raise StorageError(
                f"Cannot read database file: {self._path}: {error}"
            ) from error

        return rows
