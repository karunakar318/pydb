import pytest

from pydb.errors import SerializationError, StorageError
from pydb.file_header import HEADER_SIZE, PAGE_SIZE
from pydb.page import ROWS_PER_PAGE
from pydb.pager import Pager
from pydb.row import Row
from pydb.serialization import serialize_row
from pydb.storage import Storage


@pytest.mark.parametrize(
    "count, expected_pages",
    [
        (0, 0),
        (1, 1),
        (112, 1),
        (113, 1),
        (114, 2),
        (226, 2),
        (227, 3),
        (230, 3),
    ],
)
def test_storage_page_allocation(tmp_path, count, expected_pages):
    path = tmp_path / "users.db"
    storage = Storage(path)

    for i in range(count):
        storage.append(Row(i, f"user{i}"))

    pager = Pager(path)

    assert storage.row_count() == count
    assert pager.page_count() == expected_pages
    assert path.stat().st_size == (HEADER_SIZE + expected_pages * PAGE_SIZE)


def test_storage_reads_across_page_boundaries(tmp_path):
    storage = Storage(tmp_path / "users.db")

    for i in range(230):
        storage.append(Row(i, f"user{i}"))

    for index in [0, 112, 113, 114, 225, 226, 229]:
        assert storage.read(index) == Row(index, f"user{index}")


def test_storage_multi_page_scan(tmp_path):
    storage = Storage(tmp_path / "users.db")

    rows = [Row(i, f"user{i}") for i in range(230)]

    for row in rows:
        storage.append(row)

    assert storage.read_all() == rows


def test_storage_multi_page_persistence(tmp_path):
    path = tmp_path / "users.db"
    storage = Storage(path)

    rows = [Row(i, f"user{i}") for i in range(230)]

    for row in rows:
        storage.append(row)

    reopened = Storage(path)

    assert reopened.row_count() == 230
    assert reopened.read_all() == rows


def test_storage_appends_after_reopening_full_page(tmp_path):
    path = tmp_path / "users.db"
    storage = Storage(path)

    for i in range(ROWS_PER_PAGE):
        storage.append(Row(i, f"user{i}"))

    reopened = Storage(path)

    row = Row(500, "karun")
    reopened.append(row)

    pager = Pager(path)

    assert pager.page_count() == 2
    assert pager.read_page(0).is_full
    assert pager.read_page(1).row_count == 1
    assert reopened.read(ROWS_PER_PAGE) == row


@pytest.mark.parametrize("count", [0, 113])
def test_invalid_row_does_not_allocate_page(tmp_path, count):
    path = tmp_path / "users.db"
    storage = Storage(path)

    for i in range(count):
        storage.append(Row(i, f"user{i}"))

    before = path.read_bytes()

    with pytest.raises(SerializationError):
        storage.append(Row(999, "a" * 33))

    assert path.read_bytes() == before
    assert storage.row_count() == count


def test_storage_skips_empty_pages(tmp_path):
    path = tmp_path / "users.db"
    pager = Pager(path)

    for _ in range(5):
        pager.allocate_page()

    first_page = pager.read_page(1)
    first_page.append_row(Row(100, "karun"))
    pager.write_page(1, first_page)

    second_page = pager.read_page(3)
    second_page.append_row(Row(500, "shiva"))
    pager.write_page(3, second_page)

    storage = Storage(path)

    assert storage.row_count() == 2
    assert storage.read(0) == Row(100, "karun")
    assert storage.read(1) == Row(500, "shiva")

    assert storage.read_all() == [
        Row(100, "karun"),
        Row(500, "shiva"),
    ]


@pytest.mark.parametrize("index", [True, False, 1.5, "0", None])
def test_storage_rejects_invalid_index_types(tmp_path, index):
    storage = Storage(tmp_path / "users.db")
    storage.append(Row(1, "karun"))

    with pytest.raises(StorageError):
        storage.read(index)


def test_storage_preserves_legacy_database(tmp_path):
    path = tmp_path / "legacy.db"

    data = serialize_row(Row(1, "karun"))
    path.write_bytes(data)

    with pytest.raises(StorageError):
        Storage(path)

    assert path.read_bytes() == data
