from pydb.commands import InsertCommand, SelectCommand
from pydb.row import Row
from pydb.table import Table


class Executor:
    def __init__(self, table: Table) -> None:
        self._table = table

    def execute_insert(self, command: InsertCommand) -> None:
        row = Row(command.user_id, command.username)
        self._table.insert(row)

    def execute_select(self, command: SelectCommand) -> list[Row]:
        return self._table.select_all()
