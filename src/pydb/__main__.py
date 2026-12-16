from pydb.executor import Executor
from pydb.repl import start_repl
from pydb.table import Table


def main() -> None:
    print("Welcome to PyDB")
    print("Database Engine v0.1.0")

    table = Table()
    executor = Executor(table)

    start_repl(executor)


if __name__ == "__main__":
    main()
