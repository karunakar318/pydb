from pydb.commands import InsertCommand, SelectCommand
from pydb.errors import DuplicateIDError, ParseError
from pydb.executor import Executor
from pydb.parser import parse_command


def start_repl(executor: Executor) -> None:
    while True:
        command = input("db > ")

        if command.strip() == ".exit":
            break
        try:
            result = parse_command(command)
            if result is None:
                continue
            if isinstance(result, InsertCommand):
                executor.execute_insert(result)
                print("Inserted successfully.")
            elif isinstance(result, SelectCommand):
                rows = executor.execute_select(result)
                for row in rows:
                    print(f"{row.user_id},{row.username}")
        except (ParseError, DuplicateIDError) as error:
            print(f"Error: {error}")
