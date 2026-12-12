import pytest

from pydb.errors import DuplicateIDError
from pydb.row import Row
from pydb.table import Table


def test_empty_table():
    table = Table()
    assert table.select_all() == []


def test_insert_row():
    table = Table()
    row = Row(1, "karun")

    table.insert(row)

    assert table.select_all() == [row]


def test_insert_multiple_rows():
    table = Table()
    row1 = Row(1, "karun")
    row2 = Row(2, "shiva")

    table.insert(row1)
    table.insert(row2)

    assert table.select_all() == [row1, row2]


def test_duplicate_id():
    table = Table()
    table.insert(Row(1, "karun"))

    with pytest.raises(DuplicateIDError):
        table.insert(Row(1, "john"))

    assert table.select_all() == [Row(1, "karun")]


def test_select_returns_copy():
    table = Table()
    table.insert(Row(1, "karun"))

    result = table.select_all()
    result.clear()

    assert table.select_all() == [Row(1, "karun")]


def test_independent_tables():
    table1 = Table()
    table2 = Table()

    table1.insert(Row(1, "karun"))

    assert table2.select_all() == []
