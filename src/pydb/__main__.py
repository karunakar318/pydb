import argparse
import sys
from importlib.metadata import version
from pathlib import Path

from pydb.errors import DatabaseError
from pydb.executor import Executor
from pydb.repl import start_repl
from pydb.storage import Storage
from pydb.table import Table


def main(argv: list[str] | None = None) -> int:
    app_version = version("pydb")

    parser = argparse.ArgumentParser(
        prog="pydb",
        description="PyDB database engine",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"PyDB {app_version}",
    )

    parser.add_argument(
        "database",
        nargs="?",
        type=Path,
        default=None,
        help="Path to the database file",
    )

    args = parser.parse_args(argv)

    database_path: Path | None = args.database

    try:
        if database_path is None:
            table = Table()
        else:
            storage = Storage(database_path)
            table = Table(storage)

    except DatabaseError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    executor = Executor(table)

    print("Welcome to PyDB")
    print(f"Database Engine v{app_version}")

    start_repl(executor)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
