import pytest

from pydb.errors import (
    DuplicateIDError,
    SerializationError,
    StorageError,
)
from pydb.file_header import HEADER_SIZE, PAGE_SIZE
from pydb.page import PAGE_HEADER_SIZE
from pydb.row import Row
from pydb.serialization import ROW_SIZE
from pydb.storage import Storage
from pydb.table import Table


def test_persistent_table_starts_empty(tmp_path):
    storage = Storage(tmp_path / "users.db")
    table = Table(storage)

    assert table.select_all() == []
    assert storage.row_count() == 0


def test_persistent_table_insert(tmp_path):
    path = tmp_path / "users.db"
    storage = Storage(path)
    table = Table(storage)

    row = Row(1, "karun")

    table.insert(row)

    assert table.select_all() == [row]
    assert storage.read_all() == [row]
    assert path.stat().st_size == HEADER_SIZE + PAGE_SIZE


def test_persistent_table_loads_existing_rows(tmp_path):
    path = tmp_path / "users.db"
    storage = Storage(path)

    rows = [
        Row(100, "karun"),
        Row(500, "shiva"),
        Row(20, "john"),
    ]

    for row in rows:
        storage.append(row)

    original_data = path.read_bytes()

    table = Table(Storage(path))

    assert table.select_all() == rows
    assert path.read_bytes() == original_data
    assert storage.row_count() == 3


def test_persistent_table_rejects_duplicate_after_reopening(tmp_path):
    path = tmp_path / "users.db"

    table = Table(Storage(path))
    table.insert(Row(1, "karun"))

    reopened_table = Table(Storage(path))

    before = path.read_bytes()

    with pytest.raises(DuplicateIDError):
        reopened_table.insert(Row(1, "john"))

    assert reopened_table.select_all() == [Row(1, "karun")]
    assert path.read_bytes() == before


def test_persistent_table_rejects_unserializable_row(tmp_path):
    path = tmp_path / "users.db"
    storage = Storage(path)
    table = Table(storage)

    table.insert(Row(1, "karun"))

    before = path.read_bytes()

    with pytest.raises(SerializationError):
        table.insert(Row(2, "a" * 33))

    assert path.read_bytes() == before
    assert table.select_all() == [Row(1, "karun")]

    table.insert(Row(2, "shiva"))

    assert storage.row_count() == 2


def test_persistent_table_rejects_existing_duplicate_ids(tmp_path):
    storage = Storage(tmp_path / "users.db")

    storage.append(Row(1, "karun"))
    storage.append(Row(1, "john"))

    with pytest.raises(DuplicateIDError):
        Table(storage)

    assert storage.row_count() == 2


def test_persistent_table_rejects_corrupted_records(tmp_path):
    path = tmp_path / "corrupted.db"

    storage = Storage(path)

    storage.append(Row(1, "karun"))

    with path.open("r+b") as file:
        file.seek(HEADER_SIZE + PAGE_HEADER_SIZE)

        file.write(bytes(ROW_SIZE))

    reopened = Storage(path)

    with pytest.raises(
        StorageError,
        match="Invalid record at slot 0",
    ):
        Table(reopened)


def test_persistent_table_handles_deleted_database(tmp_path):
    path = tmp_path / "users.db"
    storage = Storage(path)
    table = Table(storage)

    table.insert(Row(1, "karun"))

    path.unlink()

    with pytest.raises(StorageError):
        table.insert(Row(2, "shiva"))

    with pytest.raises(StorageError):
        table.select_all()

    with pytest.raises(StorageError):
        table.insert(Row(3, "john"))

    assert not path.exists()


def test_persistent_table_handles_uncertain_write(
    tmp_path,
    monkeypatch,
):
    path = tmp_path / "users.db"
    storage = Storage(path)
    table = Table(storage)

    original_append = storage.append

    def failing_append(row):
        original_append(row)
        raise StorageError("Simulated storage failure")

    monkeypatch.setattr(storage, "append", failing_append)

    with pytest.raises(StorageError):
        table.insert(Row(1, "karun"))

    with pytest.raises(StorageError):
        table.select_all()

    with pytest.raises(StorageError):
        table.insert(Row(2, "shiva"))

    reopened_table = Table(Storage(path))

    assert reopened_table.select_all() == [Row(1, "karun")]
