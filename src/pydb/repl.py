from pydb.errors import ParseError
from pydb.parser import parse_command


def start_repl() -> None:
    while True:
        command = input("db > ")

        if command.strip() == ".exit":
            break
        try:
            result = parse_command(command)
        except ParseError as error:
            print(f"Error: {error}")

            continue
        if result is None:
            continue

        print(result)
