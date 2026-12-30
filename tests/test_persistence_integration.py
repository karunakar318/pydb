import subprocess
import sys

from pydb.file_header import HEADER_SIZE, PAGE_SIZE
from pydb.page import PAGE_HEADER_SIZE
from pydb.pager import Pager
from pydb.row import Row
from pydb.serialization import ROW_SIZE
from pydb.storage import Storage


def run_database(
    *arguments: str,
    commands: str = "",
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "pydb", *arguments],
        input=commands,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )


def test_database_persists_records_across_sessions(tmp_path):
    path = tmp_path / "users.db"

    first = run_database(
        str(path),
        commands="insert 1 karun\ninsert 2 shiva\n.exit\n",
    )

    assert first.returncode == 0
    assert first.stdout.count("Inserted successfully.") == 2

    assert path.exists()
    assert path.stat().st_size == HEADER_SIZE + PAGE_SIZE

    second = run_database(
        str(path),
        commands="select\n.exit\n",
    )

    assert second.returncode == 0
    assert "1,karun\n" in second.stdout
    assert "2,shiva\n" in second.stdout

    assert second.stderr == ""


def test_database_appends_after_restart(tmp_path):
    path = tmp_path / "users.db"

    first = run_database(
        str(path),
        commands="insert 1 karun\n.exit\n",
    )

    assert first.returncode == 0

    second = run_database(
        str(path),
        commands="insert 2 shiva\n.exit\n",
    )

    assert second.returncode == 0
    assert "Inserted successfully." in second.stdout

    third = run_database(
        str(path),
        commands="select\n.exit\n",
    )

    assert third.returncode == 0
    assert "1,karun\n" in third.stdout
    assert "2,shiva\n" in third.stdout

    assert path.stat().st_size == HEADER_SIZE + PAGE_SIZE


def test_database_rejects_duplicate_id_after_restart(tmp_path):
    path = tmp_path / "users.db"

    first = run_database(
        str(path),
        commands="insert 1 karun\n.exit\n",
    )

    assert first.returncode == 0

    original_data = path.read_bytes()

    second = run_database(
        str(path),
        commands="insert 1 john\nselect\n.exit\n",
    )

    assert second.returncode == 0
    assert "Error: ID 1 already exists" in second.stdout
    assert "1,karun\n" in second.stdout
    assert "1,john\n" not in second.stdout

    assert path.read_bytes() == original_data


def test_database_files_are_independent(tmp_path):
    first_path = tmp_path / "first.db"
    second_path = tmp_path / "second.db"

    first = run_database(
        str(first_path),
        commands="insert 1 karun\n.exit\n",
    )

    second = run_database(
        str(second_path),
        commands="insert 1 shiva\n.exit\n",
    )

    assert first.returncode == 0
    assert second.returncode == 0

    assert Storage(first_path).read_all() == [Row(1, "karun")]

    assert Storage(second_path).read_all() == [Row(1, "shiva")]


def test_database_recovers_from_serialization_error(tmp_path):
    path = tmp_path / "users.db"

    oversized_username = "a" * 33

    result = run_database(
        str(path),
        commands=(f"insert 1 {oversized_username}\ninsert 2 karun\nselect\n.exit\n"),
    )

    assert result.returncode == 0
    assert "Username cannot exceed 32 bytes" in result.stdout
    assert "2,karun\n" in result.stdout

    assert path.stat().st_size == HEADER_SIZE + PAGE_SIZE

    assert Storage(path).read_all() == [Row(2, "karun")]


def test_database_rejects_invalid_file_size(tmp_path):
    path = tmp_path / "corrupted.db"

    Pager(path)

    with path.open("ab") as file:
        file.write(b"ABC")

    original = path.read_bytes()

    result = run_database(str(path))

    assert result.returncode == 1
    assert "Invalid database file size" in result.stderr
    assert path.read_bytes() == original


def test_database_rejects_corrupted_record(tmp_path):
    path = tmp_path / "corrupted.db"

    storage = Storage(path)

    storage.append(Row(1, "karun"))

    with path.open("r+b") as file:
        file.seek(HEADER_SIZE + PAGE_HEADER_SIZE)

        file.write(bytes(ROW_SIZE))

    original = path.read_bytes()

    result = run_database(str(path))

    assert result.returncode == 1
    assert "Invalid record" in result.stderr
    assert path.read_bytes() == original


def test_database_rejects_existing_duplicate_records(tmp_path):
    path = tmp_path / "users.db"

    storage = Storage(path)

    storage.append(Row(1, "karun"))
    storage.append(Row(1, "john"))

    original_data = path.read_bytes()

    result = run_database(str(path))

    assert result.returncode == 1
    assert "ID 1 already exists" in result.stderr
    assert "db >" not in result.stdout

    assert path.read_bytes() == original_data


def test_database_rejects_missing_parent_directory(tmp_path):
    path = tmp_path / "missing" / "users.db"

    result = run_database(str(path))

    assert result.returncode == 1
    assert "Cannot open database file" in result.stderr
    assert not path.exists()


def test_database_cli_help():
    result = run_database("--help")

    assert result.returncode == 0
    assert "usage:" in result.stdout
    assert "database" in result.stdout
    assert "db >" not in result.stdout
    assert result.stderr == ""


def test_database_rejects_extra_cli_arguments(tmp_path):
    first_path = tmp_path / "first.db"
    second_path = tmp_path / "second.db"

    result = run_database(
        str(first_path),
        str(second_path),
    )

    assert result.returncode == 2
    assert "unrecognized arguments" in result.stderr

    assert not first_path.exists()
    assert not second_path.exists()


def test_database_cli_version():
    result = run_database("--version")

    assert result.returncode == 0
    assert result.stdout.strip() == "PyDB 0.3.0"
    assert result.stderr == ""
