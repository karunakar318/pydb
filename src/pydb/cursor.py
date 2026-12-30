from pydb.errors import CursorError
from pydb.page import Page
from pydb.pager import Pager
from pydb.row import Row


class Cursor:
    def __init__(self, pager: Pager) -> None:
        self._pager = pager
        self._page_count = pager.page_count()

        self._page: Page | None = None
        self._page_number = 0
        self._slot_number = 0

        self._seek_nonempty_page(0)

    @property
    def at_end(self) -> bool:
        return self._page is None

    @property
    def page_number(self) -> int | None:
        if self.at_end:
            return None

        return self._page_number

    @property
    def slot_number(self) -> int | None:
        if self.at_end:
            return None

        return self._slot_number

    def _seek_nonempty_page(self, start: int) -> None:
        for page_number in range(start, self._page_count):
            page = self._pager.read_page(page_number)

            if not page.is_empty:
                self._page = page
                self._page_number = page_number
                self._slot_number = 0
                return

        self._page = None
        self._page_number = self._page_count
        self._slot_number = 0

    def read_row(self) -> Row:
        if self._page is None:
            raise CursorError("Cursor is at end")

        return self._page.read_row(self._slot_number)

    def advance(self) -> None:
        if self._page is None:
            return

        next_slot = self._slot_number + 1

        if next_slot < self._page.row_count:
            self._slot_number = next_slot
            return

        self._seek_nonempty_page(self._page_number + 1)
