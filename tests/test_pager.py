import pytest

from pydb.errors import (
    DatabaseError,
    FileHeaderError,
    PageError,
    PagerError,
)
from pydb.file_header import (
    HEADER_SIZE,
    PAGE_SIZE,
    FileHeader,
    serialize_header,
)
from pydb.page import (
    DATA_PAGE_TYPE,
    PAGE_HEADER_SIZE,
    PAGE_HEADER_STRUCT,
    Page,
)
from pydb.pager import Pager
from pydb.row import Row
from pydb.serialization import ROW_SIZE, serialize_row


def build_populated_page(rows: list[Row]) -> Page:
    data = bytearray(Page().to_bytes())

    for slot_number, row in enumerate(rows):
        offset = PAGE_HEADER_SIZE + slot_number * ROW_SIZE

        data[offset : offset + ROW_SIZE] = serialize_row(row)

    PAGE_HEADER_STRUCT.pack_into(
        data,
        0,
        DATA_PAGE_TYPE,
        len(rows),
        bytes(8),
    )

    return Page.from_bytes(bytes(data))


def test_pager_error_inheritance():
    assert issubclass(PagerError, DatabaseError)


def test_pager_creates_database_file(tmp_path):
    path = tmp_path / "users.db"

    Pager(path)

    assert path.exists()
    assert path.is_file()


def test_pager_initial_file_size(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    assert path.stat().st_size == HEADER_SIZE
    assert pager.page_count() == 0


def test_pager_writes_exact_file_header(tmp_path):
    path = tmp_path / "users.db"

    Pager(path)

    assert path.read_bytes() == serialize_header(FileHeader())


def test_pager_accepts_string_path(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(str(path))

    assert path.exists()
    assert pager.page_count() == 0


def test_pager_reopens_existing_database(tmp_path):
    path = tmp_path / "users.db"

    first = Pager(path)

    first.allocate_page()

    original_data = path.read_bytes()

    second = Pager(path)

    assert second.page_count() == 1
    assert path.read_bytes() == original_data


def test_pager_rejects_existing_empty_file(tmp_path):
    path = tmp_path / "empty.db"

    path.touch()

    with pytest.raises(
        PagerError,
        match="Invalid database file header",
    ):
        Pager(path)

    assert path.stat().st_size == 0


def test_pager_rejects_legacy_database(tmp_path):
    path = tmp_path / "legacy.db"

    original = serialize_row(Row(1, "karun"))

    path.write_bytes(original)

    with pytest.raises(
        PagerError,
        match="Invalid database file header",
    ) as error:
        Pager(path)

    assert isinstance(error.value.__cause__, FileHeaderError)
    assert path.read_bytes() == original


def test_pager_rejects_invalid_magic(tmp_path):
    path = tmp_path / "invalid.db"

    data = bytearray(serialize_header(FileHeader()))

    data[0] = 0

    path.write_bytes(data)

    with pytest.raises(
        PagerError,
        match="Invalid database file header",
    ):
        Pager(path)

    assert path.read_bytes() == bytes(data)


@pytest.mark.parametrize("extra_bytes", [1, 36, 100, 4095])
def test_pager_rejects_incomplete_page(tmp_path, extra_bytes):
    path = tmp_path / "incomplete.db"

    data = serialize_header(FileHeader()) + bytes(extra_bytes)

    path.write_bytes(data)

    with pytest.raises(
        PagerError,
        match="Invalid database file size",
    ):
        Pager(path)

    assert path.read_bytes() == data


def test_pager_rejects_missing_parent_directory(tmp_path):
    path = tmp_path / "missing" / "users.db"

    with pytest.raises(PagerError) as error:
        Pager(path)

    assert isinstance(error.value.__cause__, FileNotFoundError)


def test_pager_rejects_directory_path(tmp_path):
    with pytest.raises(PagerError):
        Pager(tmp_path)


def test_allocate_first_page(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    page_number = pager.allocate_page()

    assert page_number == 0
    assert pager.page_count() == 1
    assert path.stat().st_size == HEADER_SIZE + PAGE_SIZE


def test_allocate_multiple_pages(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    page_numbers = [pager.allocate_page() for _ in range(5)]

    assert page_numbers == [0, 1, 2, 3, 4]
    assert pager.page_count() == 5
    assert path.stat().st_size == HEADER_SIZE + 5 * PAGE_SIZE


def test_allocated_page_exact_binary_layout(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    expected = serialize_header(FileHeader()) + Page().to_bytes()

    assert path.read_bytes() == expected


def test_allocate_preserves_existing_data(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    page = build_populated_page([Row(1, "karun")])

    pager.write_page(0, page)

    original = path.read_bytes()

    pager.allocate_page()

    assert path.read_bytes() == original + Page().to_bytes()


def test_allocate_after_reopening(tmp_path):
    path = tmp_path / "users.db"

    first = Pager(path)

    first.allocate_page()
    first.allocate_page()

    second = Pager(path)

    assert second.allocate_page() == 2
    assert second.page_count() == 3


def test_read_empty_page(tmp_path):
    pager = Pager(tmp_path / "users.db")

    page_number = pager.allocate_page()

    page = pager.read_page(page_number)

    assert isinstance(page, Page)
    assert page.is_empty
    assert len(page.to_bytes()) == PAGE_SIZE


def test_read_page_returns_independent_objects(tmp_path):
    pager = Pager(tmp_path / "users.db")

    pager.allocate_page()

    first = pager.read_page(0)
    second = pager.read_page(0)

    assert first is not second
    assert first.to_bytes() == second.to_bytes()


@pytest.mark.parametrize("page_number", [-1, 2, 100])
def test_read_rejects_out_of_range_page(tmp_path, page_number):
    pager = Pager(tmp_path / "users.db")

    pager.allocate_page()
    pager.allocate_page()

    with pytest.raises(
        PagerError,
        match="Page number out of range",
    ):
        pager.read_page(page_number)


@pytest.mark.parametrize("page_number", [True, False, 1.5, "0", None])
def test_read_rejects_invalid_page_number_type(tmp_path, page_number):
    pager = Pager(tmp_path / "users.db")

    pager.allocate_page()

    with pytest.raises(
        PagerError,
        match="Page number must be an integer",
    ):
        pager.read_page(page_number)


def test_read_rejects_unallocated_page(tmp_path):
    pager = Pager(tmp_path / "users.db")

    with pytest.raises(
        PagerError,
        match="Page number out of range",
    ):
        pager.read_page(0)


def test_write_and_read_page(tmp_path):
    pager = Pager(tmp_path / "users.db")

    pager.allocate_page()

    original = build_populated_page(
        [
            Row(1, "karun"),
            Row(2, "shiva"),
        ]
    )

    pager.write_page(0, original)

    restored = pager.read_page(0)

    assert restored.row_count == 2
    assert restored.to_bytes() == original.to_bytes()


def test_write_does_not_change_file_size(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    original_size = path.stat().st_size

    page = build_populated_page([Row(1, "karun")])

    pager.write_page(0, page)

    assert path.stat().st_size == original_size
    assert pager.page_count() == 1


def test_write_preserves_other_pages(tmp_path):
    pager = Pager(tmp_path / "users.db")

    for _ in range(3):
        pager.allocate_page()

    first = pager.read_page(0).to_bytes()
    third = pager.read_page(2).to_bytes()

    replacement = build_populated_page([Row(10, "karun")])

    pager.write_page(1, replacement)

    assert pager.read_page(0).to_bytes() == first
    assert pager.read_page(1).to_bytes() == replacement.to_bytes()
    assert pager.read_page(2).to_bytes() == third


def test_write_preserves_file_header(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    header_before = path.read_bytes()[:HEADER_SIZE]

    page = build_populated_page([Row(1, "karun")])

    pager.write_page(0, page)

    assert path.read_bytes()[:HEADER_SIZE] == header_before


@pytest.mark.parametrize("page_number", [-1, 1, 100])
def test_write_rejects_out_of_range_page(tmp_path, page_number):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    original = path.read_bytes()

    with pytest.raises(
        PagerError,
        match="Page number out of range",
    ):
        pager.write_page(page_number, Page())

    assert path.read_bytes() == original


@pytest.mark.parametrize("page_number", [True, False, 0.5, "0", None])
def test_write_rejects_invalid_page_number_type(tmp_path, page_number):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    original = path.read_bytes()

    with pytest.raises(
        PagerError,
        match="Page number must be an integer",
    ):
        pager.write_page(page_number, Page())

    assert path.read_bytes() == original


def test_page_persists_after_reopening(tmp_path):
    path = tmp_path / "users.db"

    first = Pager(path)

    page_number = first.allocate_page()

    original = build_populated_page(
        [
            Row(100, "karun"),
            Row(500, "shiva"),
            Row(20, "john"),
        ]
    )

    first.write_page(page_number, original)

    second = Pager(path)

    restored = second.read_page(page_number)

    assert second.page_count() == 1
    assert restored.row_count == 3
    assert restored.to_bytes() == original.to_bytes()


def test_pager_rejects_corrupted_page(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    with path.open("r+b") as file:
        file.seek(HEADER_SIZE)
        file.write(b"\x00")

    assert pager.page_count() == 1

    with pytest.raises(
        PagerError,
        match="Invalid page 0",
    ) as error:
        pager.read_page(0)

    assert isinstance(error.value.__cause__, PageError)


def test_pager_detects_header_corruption_after_initialization(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    with path.open("r+b") as file:
        file.seek(0)
        file.write(b"\x00")

    with pytest.raises(
        PagerError,
        match="Invalid database file header",
    ):
        pager.page_count()


def test_pager_detects_file_truncation(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    with path.open("r+b") as file:
        file.truncate(HEADER_SIZE + PAGE_SIZE - 1)

    with pytest.raises(
        PagerError,
        match="Invalid database file size",
    ):
        pager.page_count()


def test_write_rejects_invalid_page(tmp_path, monkeypatch):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    page = Page()

    original = path.read_bytes()

    monkeypatch.setattr(
        page,
        "to_bytes",
        lambda: bytes(PAGE_SIZE),
    )

    with pytest.raises(
        PagerError,
        match="Cannot write invalid page",
    ):
        pager.write_page(0, page)

    assert path.read_bytes() == original


def test_page_count_handles_deleted_database(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    path.unlink()

    with pytest.raises(PagerError) as error:
        pager.page_count()

    assert isinstance(error.value.__cause__, FileNotFoundError)
    assert not path.exists()


def test_allocate_handles_deleted_database(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    path.unlink()

    with pytest.raises(PagerError) as error:
        pager.allocate_page()

    assert isinstance(error.value.__cause__, FileNotFoundError)
    assert not path.exists()


def test_read_handles_deleted_database(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    path.unlink()

    with pytest.raises(PagerError) as error:
        pager.read_page(0)

    assert isinstance(error.value.__cause__, FileNotFoundError)


def test_write_handles_deleted_database(tmp_path):
    path = tmp_path / "users.db"

    pager = Pager(path)

    pager.allocate_page()

    path.unlink()

    with pytest.raises(PagerError) as error:
        pager.write_page(0, Page())

    assert isinstance(error.value.__cause__, FileNotFoundError)
    assert not path.exists()
