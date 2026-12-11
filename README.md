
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
