import pytest

from pydb.commands import InsertCommand, SelectCommand
from pydb.errors import DuplicateIDError
from pydb.executor import Executor
from pydb.row import Row
from pydb.table import Table


def test_execute_insert():
    table = Table()
    executor = Executor(table)

    executor.execute_insert(InsertCommand(1, "karun"))

    assert table.select_all() == [Row(1, "karun")]


def test_execute_multiple_inserts():
    table = Table()
    executor = Executor(table)

    executor.execute_insert(InsertCommand(1, "karun"))
    executor.execute_insert(InsertCommand(2, "shiva"))

    assert table.select_all() == [
        Row(1, "karun"),
        Row(2, "shiva"),
    ]


def test_execute_duplicate_insert():
    table = Table()
    executor = Executor(table)

    executor.execute_insert(InsertCommand(1, "karun"))

    with pytest.raises(DuplicateIDError):
        executor.execute_insert(InsertCommand(1, "john"))

    assert table.select_all() == [Row(1, "karun")]


def test_execute_select_empty_table():
    table = Table()
    executor = Executor(table)

    result = executor.execute_select(SelectCommand())

    assert result == []


def test_execute_select_multiple_rows():
    table = Table()
    executor = Executor(table)

    executor.execute_insert(InsertCommand(1, "karun"))
    executor.execute_insert(InsertCommand(2, "shiva"))

    result = executor.execute_select(SelectCommand())

    assert result == [
        Row(1, "karun"),
        Row(2, "shiva"),
    ]


def test_execute_select_returns_copy():
    table = Table()
    executor = Executor(table)

    executor.execute_insert(InsertCommand(1, "karun"))

    result = executor.execute_select(SelectCommand())
    result.clear()

    assert executor.execute_select(SelectCommand()) == [Row(1, "karun")]


def test_execute_select_result_independence():
    table = Table()
    executor = Executor(table)

    executor.execute_insert(InsertCommand(1, "karun"))

    old_result = executor.execute_select(SelectCommand())

    executor.execute_insert(InsertCommand(2, "shiva"))

    new_result = executor.execute_select(SelectCommand())

    assert old_result == [Row(1, "karun")]
    assert new_result == [
        Row(1, "karun"),
        Row(2, "shiva"),
    ]
