from pydb.commands import InsertCommand, SelectCommand
from pydb.errors import ParseError


def parse_command(command: str) -> InsertCommand | SelectCommand | None:
    tokens = command.split()
    if not tokens:
        return None
    operation = tokens[0].lower()
    if operation == "insert":
        if len(tokens) != 3:
            raise ParseError("Usage: insert <id> <username>")
        try:
            user_id = int(tokens[1])
        except ValueError:
            raise ParseError("ID must be an integer") from None
        if user_id < 0:
            raise ParseError("ID cannot be negative")
        username = tokens[2]

        return InsertCommand(user_id, username)
    if operation == "select":
        if len(tokens) != 1:
            raise ParseError("Usage: select")
        return SelectCommand()
    raise ParseError(f"Unknown command: {tokens[0]}")
