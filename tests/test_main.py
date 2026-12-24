from pydb.__main__ import main


def test_main_prints_welcome_message(capsys, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt: ".exit")

    main([])

    captured = capsys.readouterr()

    assert "Welcome to PyDB" in captured.out
    assert "Database Engine v0.1.0" in captured.out
