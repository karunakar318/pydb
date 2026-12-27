import pytest

from pydb.errors import DatabaseError, DeserializationError, PageError
from pydb.page import (
    DATA_PAGE_TYPE,
    PAGE_HEADER_SIZE,
    PAGE_HEADER_STRUCT,
    PAGE_SIZE,
    ROWS_PER_PAGE,
    UNUSED_BYTES,
    Page,
)
from pydb.row import Row
from pydb.serialization import ROW_SIZE, serialize_row


def build_page_data(rows: list[Row]) -> bytes:
    data = bytearray(PAGE_SIZE)

    PAGE_HEADER_STRUCT.pack_into(
        data,
        0,
        DATA_PAGE_TYPE,
        len(rows),
        bytes(8),
    )

    for slot_number, row in enumerate(rows):
        offset = PAGE_HEADER_SIZE + slot_number * ROW_SIZE

        data[offset : offset + ROW_SIZE] = serialize_row(row)

    return bytes(data)


def test_page_constants():
    assert PAGE_SIZE == 4096
    assert PAGE_HEADER_SIZE == 16
    assert PAGE_HEADER_STRUCT.size == 16
    assert ROW_SIZE == 36
    assert ROWS_PER_PAGE == 113
    assert UNUSED_BYTES == 12
    assert DATA_PAGE_TYPE == 1


def test_page_error_inheritance():
    assert issubclass(PageError, DatabaseError)


def test_empty_page_properties():
    page = Page()

    assert page.page_type == DATA_PAGE_TYPE
    assert page.row_count == 0
    assert page.remaining_slots == ROWS_PER_PAGE
    assert page.is_empty
    assert not page.is_full


def test_empty_page_exact_binary_layout():
    page = Page()

    expected = b"\x01\x00\x00\x00" + bytes(4092)

    assert page.to_bytes() == expected


def test_page_returns_fixed_size_bytes():
    data = Page().to_bytes()

    assert isinstance(data, bytes)
    assert len(data) == PAGE_SIZE


def test_independent_pages():
    first = Page()
    second = Page()

    assert first is not second
    assert first.to_bytes() == second.to_bytes()


def test_empty_page_round_trip():
    original = Page()

    restored = Page.from_bytes(original.to_bytes())

    assert restored is not original
    assert restored.to_bytes() == original.to_bytes()


def test_page_loads_existing_records():
    rows = [
        Row(100, "karun"),
        Row(500, "shiva"),
        Row(20, "john"),
    ]

    data = build_page_data(rows)

    page = Page.from_bytes(data)

    assert page.row_count == 3
    assert page.remaining_slots == 110
    assert not page.is_empty
    assert not page.is_full
    assert page.to_bytes() == data


@pytest.mark.parametrize("count", [0, 1, 112, 113])
def test_page_capacity_boundaries(count):
    rows = [Row(i, f"user{i}") for i in range(count)]

    page = Page.from_bytes(build_page_data(rows))

    assert page.row_count == count
    assert page.remaining_slots == ROWS_PER_PAGE - count
    assert page.is_empty == (count == 0)
    assert page.is_full == (count == ROWS_PER_PAGE)
    assert len(page.to_bytes()) == PAGE_SIZE


def test_page_accepts_unicode_record():
    data = build_page_data(
        [
            Row(1, "కరుణాకర్"),
            Row(2, "😀" * 8),
        ]
    )

    page = Page.from_bytes(data)

    assert page.row_count == 2
    assert page.to_bytes() == data


@pytest.mark.parametrize(
    "length",
    [0, 1, 15, 16, 4095, 4097, 8192],
)
def test_page_rejects_invalid_size(length):
    with pytest.raises(
        PageError,
        match="Page must contain exactly",
    ):
        Page.from_bytes(bytes(length))


@pytest.mark.parametrize("page_type", [0, 2, 99, 4294967295])
def test_page_rejects_unsupported_page_type(page_type):
    data = bytearray(Page().to_bytes())

    data[:4] = page_type.to_bytes(4, "little")

    with pytest.raises(PageError, match="Unsupported page type"):
        Page.from_bytes(bytes(data))


@pytest.mark.parametrize("row_count", [114, 115, 4294967295])
def test_page_rejects_invalid_row_count(row_count):
    data = bytearray(Page().to_bytes())

    data[4:8] = row_count.to_bytes(4, "little")

    with pytest.raises(PageError, match="Invalid row count"):
        Page.from_bytes(bytes(data))


@pytest.mark.parametrize("offset", [8, 12, 15])
def test_page_rejects_nonzero_reserved_bytes(offset):
    data = bytearray(Page().to_bytes())

    data[offset] = 1

    with pytest.raises(
        PageError,
        match="Reserved page header bytes must be zero",
    ):
        Page.from_bytes(bytes(data))


def test_page_rejects_invalid_record():
    data = bytearray(Page().to_bytes())

    data[4:8] = (1).to_bytes(4, "little")

    with pytest.raises(
        PageError,
        match="Invalid record at slot 0",
    ) as error:
        Page.from_bytes(bytes(data))

    assert isinstance(
        error.value.__cause__,
        DeserializationError,
    )


def test_page_rejects_invalid_utf8_record():
    data = bytearray(build_page_data([Row(1, "karun")]))

    username_offset = PAGE_HEADER_SIZE + 4

    data[username_offset] = 255

    with pytest.raises(
        PageError,
        match="Invalid record at slot 0",
    ):
        Page.from_bytes(bytes(data))


def test_page_identifies_corrupted_record_slot():
    data = bytearray(
        build_page_data(
            [
                Row(1, "karun"),
                Row(2, "shiva"),
            ]
        )
    )

    second_slot_offset = PAGE_HEADER_SIZE + ROW_SIZE

    data[second_slot_offset : second_slot_offset + ROW_SIZE] = bytes(ROW_SIZE)

    with pytest.raises(
        PageError,
        match="Invalid record at slot 1",
    ):
        Page.from_bytes(bytes(data))


def test_page_rejects_nonzero_unoccupied_slot():
    data = bytearray(build_page_data([Row(1, "karun")]))

    next_slot_offset = PAGE_HEADER_SIZE + ROW_SIZE

    data[next_slot_offset] = 1

    with pytest.raises(
        PageError,
        match="Unused page bytes must be zero",
    ):
        Page.from_bytes(bytes(data))


@pytest.mark.parametrize("offset", [4084, 4090, 4095])
def test_page_rejects_nonzero_trailing_bytes(offset):
    rows = [Row(i, f"user{i}") for i in range(ROWS_PER_PAGE)]

    data = bytearray(build_page_data(rows))

    data[offset] = 1

    with pytest.raises(
        PageError,
        match="Unused page bytes must be zero",
    ):
        Page.from_bytes(bytes(data))


def test_page_export_is_immutable():
    page = Page()

    data = bytearray(page.to_bytes())

    data[0] = 99

    assert page.page_type == DATA_PAGE_TYPE
    assert page.to_bytes()[0] == DATA_PAGE_TYPE


def test_page_preserves_binary_representation():
    original = build_page_data(
        [
            Row(256, "karun"),
            Row(500, "shiva"),
        ]
    )

    restored = Page.from_bytes(original)

    assert restored.to_bytes() == original


def test_page_does_not_enforce_primary_key_uniqueness():
    data = build_page_data(
        [
            Row(1, "karun"),
            Row(1, "shiva"),
        ]
    )

    page = Page.from_bytes(data)

    assert page.row_count == 2
