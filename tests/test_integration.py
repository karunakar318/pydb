import subprocess
import sys


def run_pydb(commands: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "pydb"],
        input=commands,
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )


def test_database_startup_and_exit():
    result = run_pydb(".exit\n")

    assert result.returncode == 0
    assert "Welcome to PyDB" in result.stdout
    assert result.stderr == ""


def test_database_insert_and_select():
    result = run_pydb("insert 1 karun\ninsert 2 shiva\nselect\n.exit\n")

    assert result.returncode == 0
    assert "1,karun" in result.stdout
    assert "2,shiva" in result.stdout
    assert result.stderr == ""


def test_database_duplicate_id():
    result = run_pydb("insert 1 karun\ninsert 1 david\nselect\n.exit\n")

    assert result.returncode == 0
    assert "Error: ID 1 already exists" in result.stdout
    assert "1,karun" in result.stdout
    assert "1,david" not in result.stdout
    assert result.stderr == ""


def test_database_recovers_from_invalid_command():
    result = run_pydb("hello\ninsert abc karun\ninsert 1 karun\nselect\n.exit\n")

    assert result.returncode == 0
    assert "Error: Unknown command: hello" in result.stdout
    assert "Error: ID must be an integer" in result.stdout
    assert "1,karun" in result.stdout
    assert result.stderr == ""


def test_database_sessions_are_independent():
    first = run_pydb("insert 1 karun\nselect\n.exit\n")

    second = run_pydb("select\n.exit\n")

    assert first.returncode == 0
    assert second.returncode == 0
    assert "1,karun" in first.stdout
    assert "1,karun" not in second.stdout
    assert first.stderr == ""
    assert second.stderr == ""


def test_database_exits_on_eof():
    result = run_pydb("insert 1 karun\n")

    assert result.returncode == 0
    assert "Inserted successfully." in result.stdout
    assert "Exiting PyDB." in result.stdout
    assert result.stderr == ""
