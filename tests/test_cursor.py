import pytest

from pydb.cursor import Cursor
from pydb.errors import CursorError, DatabaseError, PagerError
from pydb.file_header import HEADER_SIZE, PAGE_SIZE
from pydb.page import ROWS_PER_PAGE
from pydb.pager import Pager
from pydb.row import Row


def allocate_populated_page(
    pager: Pager,
    rows: list[Row],
) -> int:
    page_number = pager.allocate_page()

    page = pager.read_page(page_number)

    for row in rows:
        page.append_row(row)

    pager.write_page(page_number, page)

    return page_number


def collect_rows(cursor: Cursor) -> list[Row]:
    rows = []

    while not cursor.at_end:
        rows.append(cursor.read_row())

        cursor.advance()

    return rows


def test_cursor_error_inheritance():
    assert issubclass(CursorError, DatabaseError)


def test_cursor_empty_database(tmp_path):
    pager = Pager(tmp_path / "users.db")

    cursor = Cursor(pager)

    assert cursor.at_end
    assert cursor.page_number is None
    assert cursor.slot_number is None


def test_cursor_empty_allocated_page(tmp_path):
    pager = Pager(tmp_path / "users.db")

    pager.allocate_page()

    cursor = Cursor(pager)

    assert cursor.at_end


def test_cursor_multiple_empty_pages(tmp_path):
    pager = Pager(tmp_path / "users.db")

    for _ in range(3):
        pager.allocate_page()

    cursor = Cursor(pager)

    assert cursor.at_end
    assert collect_rows(cursor) == []


def test_cursor_initial_position(tmp_path):
    pager = Pager(tmp_path / "users.db")

    allocate_populated_page(
        pager,
        [Row(100, "karun"), Row(500, "shiva")],
    )

    cursor = Cursor(pager)

    assert not cursor.at_end
    assert cursor.page_number == 0
    assert cursor.slot_number == 0
    assert cursor.read_row() == Row(100, "karun")


def test_cursor_reads_current_record(tmp_path):
    pager = Pager(tmp_path / "users.db")

    row = Row(100, "karun")

    allocate_populated_page(pager, [row])

    cursor = Cursor(pager)

    assert cursor.read_row() == row


def test_cursor_read_does_not_advance(tmp_path):
    pager = Pager(tmp_path / "users.db")

    allocate_populated_page(
        pager,
        [Row(1, "karun"), Row(2, "shiva")],
    )

    cursor = Cursor(pager)

    first = cursor.read_row()
    second = cursor.read_row()

    assert first == second
    assert cursor.page_number == 0
    assert cursor.slot_number == 0


def test_cursor_advances_within_page(tmp_path):
    pager = Pager(tmp_path / "users.db")

    allocate_populated_page(
        pager,
        [Row(1, "karun"), Row(2, "shiva")],
    )

    cursor = Cursor(pager)

    cursor.advance()

    assert cursor.page_number == 0
    assert cursor.slot_number == 1
    assert cursor.read_row() == Row(2, "shiva")


def test_cursor_traverses_single_page(tmp_path):
    pager = Pager(tmp_path / "users.db")

    rows = [
        Row(100, "karun"),
        Row(500, "shiva"),
        Row(20, "john"),
    ]

    allocate_populated_page(pager, rows)

    cursor = Cursor(pager)

    assert collect_rows(cursor) == rows
    assert cursor.at_end


def test_cursor_advances_to_next_page(tmp_path):
    pager = Pager(tmp_path / "users.db")

    allocate_populated_page(pager, [Row(1, "karun")])
    allocate_populated_page(pager, [Row(2, "shiva")])

    cursor = Cursor(pager)

    cursor.advance()

    assert cursor.page_number == 1
    assert cursor.slot_number == 0
    assert cursor.read_row() == Row(2, "shiva")


def test_cursor_traverses_multiple_pages(tmp_path):
    pager = Pager(tmp_path / "users.db")

    first = [
        Row(100, "karun"),
        Row(500, "shiva"),
    ]

    second = [
        Row(20, "john"),
        Row(600, "david"),
    ]

    third = [
        Row(700, "mike"),
    ]

    allocate_populated_page(pager, first)
    allocate_populated_page(pager, second)
    allocate_populated_page(pager, third)

    cursor = Cursor(pager)

    assert collect_rows(cursor) == first + second + third


def test_cursor_crosses_full_page_boundary(tmp_path):
    pager = Pager(tmp_path / "users.db")

    rows = [Row(i, f"user{i}") for i in range(ROWS_PER_PAGE)]

    allocate_populated_page(pager, rows)
    allocate_populated_page(pager, [Row(113, "next")])

    cursor = Cursor(pager)

    for _ in range(ROWS_PER_PAGE - 1):
        cursor.advance()

    assert cursor.page_number == 0
    assert cursor.slot_number == 112

    cursor.advance()

    assert cursor.page_number == 1
    assert cursor.slot_number == 0
    assert cursor.read_row() == Row(113, "next")


def test_cursor_traverses_230_records(tmp_path):
    pager = Pager(tmp_path / "users.db")

    rows = [Row(i, f"user{i}") for i in range(230)]

    for start in range(0, len(rows), ROWS_PER_PAGE):
        allocate_populated_page(
            pager,
            rows[start : start + ROWS_PER_PAGE],
        )

    cursor = Cursor(pager)

    assert pager.page_count() == 3
    assert collect_rows(cursor) == rows


def test_cursor_skips_leading_empty_pages(tmp_path):
    pager = Pager(tmp_path / "users.db")

    pager.allocate_page()
    pager.allocate_page()

    allocate_populated_page(pager, [Row(1, "karun")])

    cursor = Cursor(pager)

    assert cursor.page_number == 2
    assert cursor.slot_number == 0
    assert cursor.read_row() == Row(1, "karun")


def test_cursor_skips_intermediate_empty_pages(tmp_path):
    pager = Pager(tmp_path / "users.db")

    allocate_populated_page(pager, [Row(1, "karun")])

    pager.allocate_page()
    pager.allocate_page()

    allocate_populated_page(pager, [Row(2, "shiva")])

    cursor = Cursor(pager)

    cursor.advance()

    assert cursor.page_number == 3
    assert cursor.slot_number == 0
    assert cursor.read_row() == Row(2, "shiva")


def test_cursor_skips_trailing_empty_pages(tmp_path):
    pager = Pager(tmp_path / "users.db")

    allocate_populated_page(pager, [Row(1, "karun")])

    pager.allocate_page()
    pager.allocate_page()

    cursor = Cursor(pager)

    cursor.advance()

    assert cursor.at_end
    assert cursor.page_number is None
    assert cursor.slot_number is None


def test_cursor_read_at_end_raises_error(tmp_path):
    pager = Pager(tmp_path / "users.db")

    cursor = Cursor(pager)

    with pytest.raises(CursorError, match="Cursor is at end"):
        cursor.read_row()


def test_cursor_advance_at_end_is_safe(tmp_path):
    pager = Pager(tmp_path / "users.db")

    cursor = Cursor(pager)

    for _ in range(5):
        cursor.advance()

    assert cursor.at_end


def test_cursor_reaches_end_after_last_record(tmp_path):
    pager = Pager(tmp_path / "users.db")

    allocate_populated_page(pager, [Row(1, "karun")])

    cursor = Cursor(pager)

    assert not cursor.at_end

    cursor.advance()

    assert cursor.at_end
    assert cursor.page_number is None
    assert cursor.slot_number is None

    with pytest.raises(CursorError, match="Cursor is at end"):
        cursor.read_row()


def test_independent_cursors(tmp_path):
    pager = Pager(tmp_path / "users.db")

    allocate_populated_page(
        pager,
        [
            Row(1, "karun"),
            Row(2, "shiva"),
            Row(3, "john"),
        ],
    )

    first = Cursor(pager)
    second = Cursor(pager)

    first.advance()
    first.advance()

    assert first.read_row() == Row(3, "john")
    assert second.read_row() == Row(1, "karun")


def test_cursor_does_not_modify_database(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    allocate_populated_page(
        pager,
        [Row(1, "karun"), Row(2, "shiva")],
    )

    before = path.read_bytes()

    collect_rows(Cursor(pager))

    assert path.read_bytes() == before


def test_cursor_traverses_reopened_database(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    rows = [
        Row(1, "karun"),
        Row(2, "shiva"),
    ]

    allocate_populated_page(pager, rows)

    reopened = Pager(path)

    assert collect_rows(Cursor(reopened)) == rows


def test_cursor_loads_each_page_once(tmp_path, monkeypatch):
    pager = Pager(tmp_path / "users.db")

    first = [Row(i, f"user{i}") for i in range(113)]

    second = [Row(i, f"user{i}") for i in range(113, 226)]

    third = [Row(i, f"user{i}") for i in range(226, 230)]

    allocate_populated_page(pager, first)
    allocate_populated_page(pager, second)
    allocate_populated_page(pager, third)

    loaded_pages = []

    original_read_page = pager.read_page

    def tracked_read_page(page_number):
        loaded_pages.append(page_number)

        return original_read_page(page_number)

    monkeypatch.setattr(
        pager,
        "read_page",
        tracked_read_page,
    )

    cursor = Cursor(pager)

    rows = collect_rows(cursor)

    assert len(rows) == 230
    assert loaded_pages == [0, 1, 2]


def test_cursor_rejects_corrupted_first_page(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    allocate_populated_page(pager, [Row(1, "karun")])

    with path.open("r+b") as file:
        file.seek(HEADER_SIZE)
        file.write(b"\x00")

    with pytest.raises(PagerError, match="Invalid page 0"):
        Cursor(pager)


def test_cursor_rejects_corrupted_next_page(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    allocate_populated_page(pager, [Row(1, "karun")])
    allocate_populated_page(pager, [Row(2, "shiva")])

    with path.open("r+b") as file:
        file.seek(HEADER_SIZE + PAGE_SIZE)
        file.write(b"\x00")

    cursor = Cursor(pager)

    assert cursor.read_row() == Row(1, "karun")

    with pytest.raises(PagerError, match="Invalid page 1"):
        cursor.advance()

    assert cursor.page_number == 0
    assert cursor.slot_number == 0
