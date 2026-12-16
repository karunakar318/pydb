import pytest

from pydb.commands import InsertCommand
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
