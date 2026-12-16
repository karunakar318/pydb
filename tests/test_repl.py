from pydb.executor import Executor
from pydb.repl import start_repl
from pydb.row import Row
from pydb.table import Table


def test_repl_exits(monkeypatch):
    executor = Executor(Table())

    monkeypatch.setattr("builtins.input", lambda prompt: ".exit")

    start_repl(executor)


def test_repl_executes_insert(monkeypatch, capsys):
    table = Table()
    executor = Executor(table)

    commands = iter(["insert 1 karun", ".exit"])

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl(executor)

    captured = capsys.readouterr()

    assert "Inserted successfully." in captured.out
    assert table.select_all() == [Row(1, "karun")]


def test_repl_handles_invalid_command(monkeypatch, capsys):
    executor = Executor(Table())

    commands = iter(
        [
            "hello",
            "insert 1 karun",
            "select",
            ".exit",
        ]
    )

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl(executor)

    captured = capsys.readouterr()

    assert "Error: Unknown command: hello" in captured.out
    assert "1,karun" in captured.out


def test_repl_ignores_empty_input(monkeypatch, capsys):
    executor = Executor(Table())

    commands = iter(["", "   ", ".exit"])

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl(executor)

    captured = capsys.readouterr()

    assert captured.out == ""


def test_repl_handles_duplicate_id(monkeypatch, capsys):
    table = Table()
    executor = Executor(table)

    commands = iter(
        [
            "insert 1 karun",
            "insert 1 john",
            "insert 2 shiva",
            ".exit",
        ]
    )

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl(executor)

    captured = capsys.readouterr()

    assert "Error: ID 1 already exists" in captured.out
    assert table.select_all() == [
        Row(1, "karun"),
        Row(2, "shiva"),
    ]


def test_repl_select_empty_table(monkeypatch, capsys):
    executor = Executor(Table())

    commands = iter(["select", ".exit"])

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl(executor)

    captured = capsys.readouterr()

    assert captured.out == ""


def test_repl_select_multiple_rows(monkeypatch, capsys):
    executor = Executor(Table())

    commands = iter(
        [
            "insert 1 karun",
            "insert 2 shiva",
            "select",
            ".exit",
        ]
    )

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl(executor)

    captured = capsys.readouterr()

    assert captured.out.splitlines() == [
        "Inserted successfully.",
        "Inserted successfully.",
        "1,karun",
        "2,shiva",
    ]


def test_repl_select_after_duplicate_insert(monkeypatch, capsys):
    executor = Executor(Table())

    commands = iter(
        [
            "insert 1 karun",
            "insert 1 john",
            "select",
            ".exit",
        ]
    )

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl(executor)

    captured = capsys.readouterr()

    assert captured.out.splitlines() == [
        "Inserted successfully.",
        "Error: ID 1 already exists",
        "1,karun",
    ]


def test_repl_handles_keyboard_interrupt(monkeypatch, capsys):
    executor = Executor(Table())

    def interrupted_input(prompt):
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", interrupted_input)

    start_repl(executor)

    assert "Exiting PyDB." in capsys.readouterr().out


def test_repl_handles_eof(monkeypatch, capsys):
    executor = Executor(Table())

    def closed_input(prompt):
        raise EOFError

    monkeypatch.setattr("builtins.input", closed_input)

    start_repl(executor)

    assert "Exiting PyDB." in capsys.readouterr().out
