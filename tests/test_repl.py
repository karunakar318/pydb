from pydb.repl import start_repl


def test_repl_exits(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt: ".exit")

    start_repl()


def test_repl_parses_command(monkeypatch, capsys):
    commands = iter(["insert 1 karun", ".exit"])

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl()

    captured = capsys.readouterr()

    assert "InsertCommand(user_id=1, username='karun')" in captured.out


def test_repl_handles_invalid_command(monkeypatch, capsys):
    commands = iter(["hello", "select", ".exit"])

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl()

    captured = capsys.readouterr()

    assert "Error: Unknown command: hello" in captured.out
    assert "SelectCommand()" in captured.out


def test_repl_ignores_empty_input(monkeypatch, capsys):
    commands = iter(["", "   ", ".exit"])

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl()

    captured = capsys.readouterr()

    assert captured.out == ""
