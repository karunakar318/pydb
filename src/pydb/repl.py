from pydb.commands import InsertCommand, SelectCommand
from pydb.errors import DatabaseError
from pydb.executor import Executor
from pydb.parser import parse_command


def start_repl(executor: Executor) -> None:
    while True:
        try:
            command = input("db > ")
        except KeyboardInterrupt, EOFError:
            print("\nExiting PyDB.")
            break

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

        except DatabaseError as error:
            print(f"Error: {error}")
