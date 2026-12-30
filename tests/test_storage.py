import pytest

from pydb.errors import (
    PageError,
    PagerError,
    SerializationError,
    StorageError,
)
from pydb.file_header import HEADER_SIZE, PAGE_SIZE, FileHeader, serialize_header
from pydb.page import PAGE_HEADER_SIZE
from pydb.row import Row
from pydb.serialization import ROW_SIZE
from pydb.storage import Storage


@pytest.fixture
def populated_storage(tmp_path):
    storage = Storage(tmp_path / "users.db")

    storage.append(Row(100, "karun"))
    storage.append(Row(500, "shiva"))
    storage.append(Row(20, "john"))

    return storage


def test_storage_creates_database_file(tmp_path):
    path = tmp_path / "users.db"

    storage = Storage(path)

    assert path.exists()
    assert path.is_file()
    assert storage.row_count() == 0
    assert path.stat().st_size == HEADER_SIZE


def test_storage_preserves_existing_file(tmp_path):
    path = tmp_path / "users.db"

    storage = Storage(path)
    storage.append(Row(1, "karun"))

    before = path.read_bytes()

    reopened = Storage(path)

    assert path.read_bytes() == before
    assert reopened.row_count() == 1


@pytest.mark.parametrize("size", [1, 35, 37])
def test_storage_rejects_invalid_file_size(tmp_path, size):
    path = tmp_path / "invalid.db"

    path.write_bytes(bytes(size))

    with pytest.raises(StorageError):
        Storage(path)


def test_storage_rejects_directory(tmp_path):
    with pytest.raises(StorageError) as error:
        Storage(tmp_path)

    cause = error.value.__cause__

    assert isinstance(cause, PagerError)
    assert isinstance(cause.__cause__, OSError)


def test_storage_rejects_missing_parent(tmp_path):
    path = tmp_path / "missing_directory" / "users.db"

    with pytest.raises(StorageError) as error:
        Storage(path)

    cause = error.value.__cause__

    assert isinstance(cause, PagerError)
    assert isinstance(cause.__cause__, FileNotFoundError)


def test_storage_append_exact_binary_record(tmp_path):
    path = tmp_path / "users.db"

    storage = Storage(path)

    storage.append(Row(256, "karun"))

    expected_file_header = serialize_header(FileHeader())

    expected_page_header = b"\x01\x00\x00\x00" + b"\x01\x00\x00\x00" + bytes(8)

    expected_record = b"\x00\x01\x00\x00" + b"karun" + bytes(27)

    expected_padding = bytes(PAGE_SIZE - PAGE_HEADER_SIZE - ROW_SIZE)

    expected = (
        expected_file_header + expected_page_header + expected_record + expected_padding
    )

    assert path.read_bytes() == expected


def test_storage_append_after_reopening(tmp_path):
    path = tmp_path / "users.db"

    storage = Storage(path)
    storage.append(Row(1, "karun"))

    reopened = Storage(path)
    reopened.append(Row(2, "shiva"))

    assert reopened.row_count() == 2
    assert storage.row_count() == 2

    assert path.stat().st_size == HEADER_SIZE + PAGE_SIZE

    assert storage.read_all() == [
        Row(1, "karun"),
        Row(2, "shiva"),
    ]


def test_storage_invalid_row_does_not_modify_file(tmp_path):
    path = tmp_path / "users.db"

    storage = Storage(path)
    storage.append(Row(1, "karun"))

    before = path.read_bytes()

    with pytest.raises(SerializationError):
        storage.append(Row(2, "a" * 33))

    assert path.read_bytes() == before
    assert storage.row_count() == 1


def test_storage_allows_duplicate_ids(tmp_path):
    storage = Storage(tmp_path / "users.db")

    storage.append(Row(1, "karun"))
    storage.append(Row(1, "shiva"))

    assert storage.row_count() == 2

    assert storage.read_all() == [
        Row(1, "karun"),
        Row(1, "shiva"),
    ]


@pytest.mark.parametrize(
    ("index", "expected"),
    [
        (0, Row(100, "karun")),
        (1, Row(500, "shiva")),
        (2, Row(20, "john")),
    ],
)
def test_storage_read_by_index(
    populated_storage,
    index,
    expected,
):
    assert populated_storage.read(index) == expected


@pytest.mark.parametrize("index", [-1, 3, 100])
def test_storage_rejects_invalid_index(
    populated_storage,
    index,
):
    with pytest.raises(StorageError):
        populated_storage.read(index)


def test_storage_read_empty_database(tmp_path):
    storage = Storage(tmp_path / "empty.db")

    with pytest.raises(StorageError):
        storage.read(0)


def test_storage_read_all_preserves_order(
    populated_storage,
):
    assert populated_storage.read_all() == [
        Row(100, "karun"),
        Row(500, "shiva"),
        Row(20, "john"),
    ]


def test_storage_read_all_empty_database(tmp_path):
    storage = Storage(tmp_path / "empty.db")

    assert storage.read_all() == []


def test_storage_read_all_result_independence(
    populated_storage,
):
    rows = populated_storage.read_all()

    rows.clear()

    assert populated_storage.row_count() == 3
    assert len(populated_storage.read_all()) == 3


def test_storage_read_rejects_corrupted_record(tmp_path):
    path = tmp_path / "corrupted.db"

    storage = Storage(path)

    storage.append(Row(1, "karun"))

    with path.open("r+b") as file:
        file.seek(HEADER_SIZE + PAGE_HEADER_SIZE)

        file.write(bytes(ROW_SIZE))

    with pytest.raises(
        StorageError,
        match="Invalid record at slot 0",
    ) as error:
        storage.read(0)

    cause = error.value.__cause__

    assert isinstance(cause, PagerError)
    assert isinstance(cause.__cause__, PageError)


def test_storage_scan_rejects_corrupted_record(tmp_path):
    path = tmp_path / "users.db"

    storage = Storage(path)

    for i in range(114):
        storage.append(Row(i, f"user{i}"))

    second_page_offset = HEADER_SIZE + PAGE_SIZE

    with path.open("r+b") as file:
        file.seek(second_page_offset + PAGE_HEADER_SIZE)

        file.write(bytes(ROW_SIZE))

    assert storage.read(0) == Row(0, "user0")

    with pytest.raises(
        StorageError,
        match="Invalid record at slot 0",
    ):
        storage.read_all()

    with pytest.raises(StorageError):
        storage.row_count()


def test_storage_detects_invalid_size_after_opening(
    tmp_path,
):
    path = tmp_path / "users.db"

    storage = Storage(path)

    path.write_bytes(b"ABC")

    with pytest.raises(StorageError):
        storage.row_count()

    with pytest.raises(StorageError):
        storage.append(Row(1, "karun"))

    with pytest.raises(StorageError):
        storage.read(0)

    with pytest.raises(StorageError):
        storage.read_all()

    assert path.read_bytes() == b"ABC"


def test_storage_handles_deleted_database(tmp_path):
    path = tmp_path / "users.db"

    storage = Storage(path)

    path.unlink()

    with pytest.raises(StorageError):
        storage.row_count()

    with pytest.raises(StorageError):
        storage.append(Row(1, "karun"))

    with pytest.raises(StorageError):
        storage.read(0)

    with pytest.raises(StorageError) as error:
        storage.read_all()

    cause = error.value.__cause__

    assert isinstance(cause, PagerError)
    assert isinstance(cause.__cause__, FileNotFoundError)
    assert not path.exists()

    cause = error.value.__cause__

    assert isinstance(cause, PagerError)
    assert isinstance(cause.__cause__, FileNotFoundError)
    assert not path.exists()
