from pydb.repl import start_repl


def test_repl_exits(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt: ".exit")

    start_repl()


def test_repl_echoes_command(monkeypatch, capsys):
    commands = iter(["hello", ".exit"])

    monkeypatch.setattr("builtins.input", lambda prompt: next(commands))

    start_repl()

    captured = capsys.readouterr()

    assert captured.out == "hello\n"
