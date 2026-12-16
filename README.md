
# PyDB

PyDB is a relational database engine built from scratch in Python.

## Objective

Understand database internals and professional software engineering
practices by incrementally implementing a database management system.

## Current Status

The project is in its initial development stage.

- [x] Project structure
- [x] Python virtual environment
- [x] Package configuration
- [x] Command-line entry point
- [x] Automated testing infrastructure
- [ ] In-memory database
- [ ] Persistent storage
- [ ] Page management
- [ ] Buffer pool management
- [ ] B+ tree indexing
- [ ] SQL parsing
- [ ] Query execution
- [ ] Query optimization
- [ ] Transactions
- [ ] Concurrency control
- [ ] Crash recovery
- [ ] Client-server communication

## Requirements

- Python 3.14 or newer
- Git

## Development Setup

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Running PyDB

```bash
pydb
```

Alternatively:

```bash
python -m pydb
```

## Running Tests

```bash
python -m pytest -v
```

## Code Quality

```bash
ruff check .
ruff format --check .
python -m mypy src
```

## Project Structure

| Directory | Responsibility |
|-----------|----------------|
| src/pydb/ | Database engine source code |
| tests/ | Automated tests |
| docs/ | Engineering documentation |
| docs/adr/ | Architecture decision records |

## Engineering Principles

- Separation of concerns
- Incremental development
- Automated testing
- Minimal runtime dependencies
- Clear and maintainable code
- Documented architectural decisions


# PyDB

PyDB is an educational relational database engine built
from scratch in Python to explore and understand database
management system internals.

The project incrementally implements database components,
starting with an in-memory engine and progressing toward
persistent storage, page management, indexing, query
execution, transactions, and recovery.

## Current Version

v0.1.0 - In-memory database engine

## Implemented Features

- Interactive command-line interface
- Command parsing and validation
- Structured INSERT and SELECT commands
- Immutable record representation
- In-memory table storage
- Primary-key uniqueness enforcement
- Record-level schema validation
- INSERT and SELECT execution
- Custom database exception hierarchy
- Graceful terminal interruption handling
- Unit, integration, and end-to-end testing

## Requirements

- Python 3.14
- Git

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

Install the project with development dependencies:

```bash
python -m pip install -e ".[dev]"
```

## Usage

Start the database:

```bash
pydb
```

Alternatively:

```bash
python -m pydb
```

Example session:

```text
Welcome to PyDB
Database Engine v0.1.0
db > insert 1 karun
Inserted successfully.
db > insert 2 shiva
Inserted successfully.
db > select
1,karun
2,shiva
db > insert 1 john
Error: ID 1 already exists
db > .exit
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

| Field | Type | Constraints |
| --- | --- | --- |
| user_id | Integer | Unique, nonnegative |
| username | String | Nonempty |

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

## Architecture

See [Architecture Documentation](docs/architecture.md)
for the internal design and execution flow.

Architecture decisions are documented in `docs/adr/`.

## Current Limitations

- Records are stored entirely in process memory.
- Data is lost when the database process terminates.
- Only one table with a fixed schema is supported.
- Full SQL syntax is not implemented.
- Quoted string literals are not supported.
- SELECT retrieves all records without filtering.
- No indexes or query optimizer.
- No transactions, concurrency control, or crash recovery.

## Roadmap

1. Project infrastructure
2. In-memory database engine
3. Binary serialization and persistent storage
4. Database pages and disk management
5. Buffer pool management
6. Indexing and B+ trees
7. Relational operations and SQL parsing
8. Query planning and optimization
9. Transactions and concurrency
10. Crash recovery
