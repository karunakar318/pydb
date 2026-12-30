import pytest

from pydb.errors import PageError, SerializationError
from pydb.page import (
    PAGE_HEADER_SIZE,
    PAGE_SIZE,
    ROWS_PER_PAGE,
    Page,
)
from pydb.pager import Pager
from pydb.row import Row
from pydb.serialization import ROW_SIZE, serialize_row


def test_append_first_row():
    page = Page()

    slot_number = page.append_row(Row(100, "karun"))

    assert slot_number == 0
    assert page.row_count == 1
    assert page.remaining_slots == 112
    assert not page.is_empty


def test_append_multiple_rows():
    page = Page()

    rows = [
        Row(100, "karun"),
        Row(500, "shiva"),
        Row(20, "john"),
    ]

    slots = [page.append_row(row) for row in rows]

    assert slots == [0, 1, 2]
    assert page.row_count == 3

    assert [page.read_row(slot) for slot in slots] == rows


def test_append_preserves_page_size():
    page = Page()

    page.append_row(Row(1, "karun"))

    assert len(page.to_bytes()) == PAGE_SIZE


def test_append_exact_binary_layout():
    page = Page()

    row = Row(256, "karun")

    page.append_row(row)

    expected_header = b"\x01\x00\x00\x00" + b"\x01\x00\x00\x00" + bytes(8)

    expected = (
        expected_header
        + serialize_row(row)
        + bytes(PAGE_SIZE - PAGE_HEADER_SIZE - ROW_SIZE)
    )

    assert page.to_bytes() == expected


def test_append_preserves_existing_records():
    page = Page()

    first = Row(100, "karun")

    page.append_row(first)
    page.append_row(Row(200, "shiva"))

    assert page.read_row(0) == first


def test_append_accepts_duplicate_ids():
    page = Page()

    page.append_row(Row(1, "karun"))
    page.append_row(Row(1, "shiva"))

    assert page.row_count == 2


def test_read_row_returns_row():
    page = Page()

    original = Row(1, "karun")

    page.append_row(original)

    restored = page.read_row(0)

    assert isinstance(restored, Row)
    assert restored == original
    assert restored is not original


def test_read_does_not_modify_page():
    page = Page()

    page.append_row(Row(1, "karun"))

    before = page.to_bytes()

    page.read_row(0)

    assert page.to_bytes() == before


def test_read_empty_page():
    page = Page()

    with pytest.raises(
        PageError,
        match="Slot number out of range",
    ):
        page.read_row(0)


@pytest.mark.parametrize("slot_number", [-1, 1, 112, 113, 1000])
def test_read_rejects_unoccupied_slots(slot_number):
    page = Page()

    page.append_row(Row(1, "karun"))

    with pytest.raises(
        PageError,
        match="Slot number out of range",
    ):
        page.read_row(slot_number)


@pytest.mark.parametrize(
    "slot_number",
    [True, False, 1.5, "0", None],
)
def test_read_rejects_invalid_slot_type(slot_number):
    page = Page()

    page.append_row(Row(1, "karun"))

    with pytest.raises(
        PageError,
        match="Slot number must be an integer",
    ):
        page.read_row(slot_number)


@pytest.mark.parametrize(
    "username",
    [
        "karun",
        "a" * 32,
        "కరుణాకర్",
        "😀" * 8,
    ],
)
def test_append_valid_usernames(username):
    page = Page()

    row = Row(1, username)

    page.append_row(row)

    assert page.read_row(0) == row


@pytest.mark.parametrize(
    "user_id",
    [0, 1, 4294967295],
)
def test_append_valid_id_boundaries(user_id):
    page = Page()

    row = Row(user_id, "karun")

    page.append_row(row)

    assert page.read_row(0) == row


@pytest.mark.parametrize(
    "row",
    [
        Row(1, "a" * 33),
        Row(1, "😀" * 9),
        Row(1, "karun\x00"),
        Row(1, "\ud800"),
        Row(4294967296, "karun"),
    ],
)
def test_append_serialization_failure_preserves_page(row):
    page = Page()

    page.append_row(Row(100, "existing"))

    before = page.to_bytes()

    with pytest.raises(SerializationError):
        page.append_row(row)

    assert page.row_count == 1
    assert page.to_bytes() == before


def test_append_fills_page():
    page = Page()

    for i in range(ROWS_PER_PAGE):
        assert page.append_row(Row(i, f"user{i}")) == i

    assert page.row_count == 113
    assert page.is_full
    assert page.remaining_slots == 0
    assert len(page.to_bytes()) == PAGE_SIZE


def test_read_last_slot():
    page = Page()

    for i in range(ROWS_PER_PAGE):
        page.append_row(Row(i, f"user{i}"))

    assert page.read_row(112) == Row(112, "user112")


def test_full_page_rejects_append_without_modification():
    page = Page()

    for i in range(ROWS_PER_PAGE):
        page.append_row(Row(i, f"user{i}"))

    before = page.to_bytes()

    with pytest.raises(PageError, match="Page is full"):
        page.append_row(Row(999, "overflow"))

    assert page.row_count == ROWS_PER_PAGE
    assert page.to_bytes() == before


def test_full_page_preserves_trailing_bytes():
    page = Page()

    for i in range(ROWS_PER_PAGE):
        page.append_row(Row(i, f"user{i}"))

    assert page.to_bytes()[4084:] == bytes(12)


def test_append_after_reconstruction():
    original = Page()

    original.append_row(Row(1, "karun"))

    restored = Page.from_bytes(original.to_bytes())

    slot = restored.append_row(Row(2, "shiva"))

    assert slot == 1
    assert restored.row_count == 2
    assert restored.read_row(0) == Row(1, "karun")
    assert restored.read_row(1) == Row(2, "shiva")


def test_reconstructed_page_is_independent():
    original = Page()

    original.append_row(Row(1, "karun"))

    restored = Page.from_bytes(original.to_bytes())

    restored.append_row(Row(2, "shiva"))

    assert original.row_count == 1
    assert restored.row_count == 2


def test_exported_bytes_are_independent():
    page = Page()

    snapshot = page.to_bytes()

    page.append_row(Row(1, "karun"))

    assert snapshot != page.to_bytes()
    assert Page.from_bytes(snapshot).is_empty


def test_append_does_not_automatically_persist(tmp_path):
    pager = Pager(tmp_path / "users.db")

    page_number = pager.allocate_page()

    page = pager.read_page(page_number)

    page.append_row(Row(1, "karun"))

    assert page.row_count == 1
    assert pager.read_page(page_number).row_count == 0


def test_appended_records_persist(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    page_number = pager.allocate_page()

    page = pager.read_page(page_number)

    rows = [
        Row(100, "karun"),
        Row(500, "shiva"),
        Row(20, "john"),
    ]

    for row in rows:
        page.append_row(row)

    pager.write_page(page_number, page)

    reopened = Pager(path)

    restored = reopened.read_page(page_number)

    assert restored.row_count == 3

    assert [restored.read_row(slot) for slot in range(restored.row_count)] == rows


def test_records_across_multiple_pages(tmp_path):
    pager = Pager(tmp_path / "users.db")

    first_number = pager.allocate_page()
    second_number = pager.allocate_page()

    first = pager.read_page(first_number)
    second = pager.read_page(second_number)

    first.append_row(Row(1, "karun"))
    second.append_row(Row(2, "shiva"))

    pager.write_page(first_number, first)
    pager.write_page(second_number, second)

    assert pager.read_page(0).read_row(0) == Row(1, "karun")
    assert pager.read_page(1).read_row(0) == Row(2, "shiva")
