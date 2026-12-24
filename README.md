# PyDB

PyDB is an educational relational database engine built from scratch
in Python to explore database management system internals and
professional software engineering practices.

## Current Version

v0.2.0 — Persistent Database Engine

## Implemented Features

- Interactive command-line interface.
- INSERT and SELECT command parsing and execution.
- Immutable record representation.
- Record-level validation.
- Primary-key uniqueness enforcement.
- In-memory database operation.
- Persistent file-based database operation.
- Fixed-length binary record serialization.
- UTF-8 encoding and decoding.
- Sequential and random-access record retrieval.
- Database file and record validation.
- Persistence across independent application sessions.
- Command-line database selection.
- Custom database exception hierarchy.
- Graceful terminal interruption handling.
- Unit, integration, and process-level testing.

## Requirements

- Python 3.14 or newer.
- Git.

The database engine has no third-party runtime dependencies.

## Installation

Clone the repository:

```bash
git clone https://github.com/karunakar318/pydb.git
cd pydb
```

Create and activate a virtual environment:

```bash
python3.14 -m venv .venv
source .venv/bin/activate
```

Install the project and development dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Usage

### In-Memory Mode

```bash
pydb
```

Records remain in process memory and are lost when
the application terminates.

### Persistent Mode

```bash
pydb users.db
```

PyDB creates the database file if it does not exist.

Existing records are loaded when the database is reopened.

### Example Session

```text
Welcome to PyDB
Database Engine v0.2.0
db > insert 1 karun
Inserted successfully.
db > insert 2 shiva
Inserted successfully.
db > select
1,karun
2,shiva
db > .exit
```

Restart the database:

```bash
pydb users.db
```

```text
Welcome to PyDB
Database Engine v0.2.0
db > select
1,karun
2,shiva
db > .exit
```

### Command-Line Options

```bash
pydb --help
pydb --version
```

PyDB can also be executed as a Python module:

```bash
python -m pydb users.db
```

## Supported Commands

| Command | Description |
| --- | --- |
| insert ID USERNAME | Insert a new record |
| select | Retrieve all stored records |
| .exit | Terminate the database session |

Ctrl+C and Ctrl+D also terminate the session gracefully
while waiting for input.

## Current Schema

| Field | Type | Logical Constraints |
| --- | --- | --- |
| user_id | Integer | Unique, nonnegative, not boolean |
| username | String | Nonempty and not whitespace-only |

Persistent mode additionally requires:

- User IDs between 0 and 4,294,967,295.
- Usernames containing at most 32 UTF-8 encoded bytes.
- Valid UTF-8 encodable usernames.
- No null characters in usernames.

## Binary Storage Format

Each persistent record occupies exactly 36 bytes.

| Field | Offset | Size | Representation |
| --- | --- | --- | --- |
| user_id | 0 | 4 bytes | Unsigned little-endian integer |
| username | 4 | 32 bytes | UTF-8 with zero padding |

Records are stored consecutively in the database file.

The physical offset of a record is calculated using:

    offset = row_index * ROW_SIZE

The current file format does not contain a file header
or page metadata.

## Architecture

PyDB is organized into independent components:

    REPL
      -> Parser
      -> Command
      -> Executor
      -> Table
      -> Storage
      -> Serialization / Deserialization
      -> Database File

The Table also maintains an in-memory collection of records.

Storage is optional in in-memory mode.

See [Architecture Documentation](docs/architecture.md)
for more information.

## Project Structure

| Path | Responsibility |
| --- | --- |
| src/pydb/ | Database engine source code |
| tests/ | Automated tests |
| docs/ | Engineering documentation |
| docs/adr/ | Architecture decision records |
| docs/learning/ | Database and systems learning notes |
| pyproject.toml | Package and development tool configuration |
| CHANGELOG.md | Release history |

## Development

Run automated tests:

```bash
python -m pytest -v
```

Run linting:

```bash
ruff check .
```

Verify formatting:

```bash
ruff format --check .
```

Run static type checking:

```bash
python -m mypy src
```

## Engineering Principles

- Separation of concerns.
- Incremental development.
- Dependency injection.
- Automated testing.
- Minimal runtime dependencies.
- Explicit binary storage formats.
- Clear exception boundaries.
- Documented architectural decisions.

## Current Limitations

- Single-table database with a fixed schema.
- All records are loaded into memory at startup.
- Linear duplicate ID searches.
- Persistent mode assumes a single active session per file.
- Limited command grammar.
- Quoted string literals are not supported.
- Full-table SELECT without filtering.
- No database file headers or page management.
- No indexes or query optimization.
- No transactions or concurrency control.
- No transactional crash recovery.
- No explicit crash-durability guarantee.

This project is intended for educational development,
not production workloads.

## Roadmap

- [x] Project infrastructure.
- [x] In-memory database engine.
- [x] Binary record serialization.
- [x] Persistent file-based storage.
- [ ] Database file headers.
- [ ] Database pages and disk management.
- [ ] Cursor-based record traversal.
- [ ] Buffer pool management.
- [ ] Indexing and B+ trees.
- [ ] Relational operations and SQL parsing.
- [ ] Query planning and optimization.
- [ ] Transactions.
- [ ] Concurrency control.
- [ ] Crash recovery.
- [ ] Client-server communication.

## Release History

See [CHANGELOG.md](CHANGELOG.md).