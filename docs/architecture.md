# PyDB Architecture

## Overview

PyDB v0.2.0 is a single-process, single-table database
engine supporting both in-memory and persistent storage.

The engine is organized into independent components
with clearly defined responsibilities.

## Components

| Module | Responsibility |
| --- | --- |
| __main__.py | CLI arguments and application initialization |
| repl.py | Interactive user interface |
| parser.py | Command parsing and validation |
| commands.py | Structured command representation |
| executor.py | Database operation execution |
| row.py | Immutable record representation and validation |
| table.py | Logical record management and uniqueness |
| serialization.py | Binary serialization and deserialization |
| storage.py | Physical database file operations |
| errors.py | Database exception hierarchy |

## Application Initialization

The application parses command-line arguments and
selects an operating mode.

### In-Memory Mode

    Table()
        -> Executor(table)
        -> REPL

### Persistent Mode

    Storage(database_path)
        -> Table(storage)
        -> Executor(table)
        -> REPL

Persistent table initialization reconstructs existing
records from the database file and checks primary-key
uniqueness.

Existing records are loaded without rewriting them.

## Command Execution Flow

    User input
        -> REPL
        -> Parser
        -> Command object
        -> Executor
        -> Table

In persistent mode, the Table also coordinates with
the Storage component.

## INSERT Execution

1. The REPL receives a command.
2. The parser validates and tokenizes the command.
3. An InsertCommand object is created.
4. The Executor constructs a Row object.
5. The Row validates its logical constraints.
6. The Table verifies its availability.
7. The Table checks primary-key uniqueness.
8. In persistent mode, Storage serializes and appends
   the binary record to the database file.
9. The Table appends the Row to its in-memory collection.
10. The REPL displays a success message.

## SELECT Execution

1. The parser produces a SelectCommand object.
2. The Executor invokes Table.select_all().
3. The Table verifies its availability.
4. The Table returns a shallow copy of its record list.
5. The Executor returns the result to the REPL.
6. The REPL formats and displays the records.

SELECT currently operates on the in-memory collection
rather than reading individual records from disk.

## Logical Record Representation

Records are represented by immutable Python dataclasses.

Each Row contains:

- user_id: int
- username: str

The Table maintains a list of references to Row objects.

## Physical Record Representation

Each serialized record occupies exactly 36 bytes.

| Field | Offset | Size |
| --- | --- | --- |
| User ID | 0 | 4 bytes |
| Username | 4 | 32 bytes |

User IDs are unsigned little-endian integers.

Usernames use UTF-8 encoding and are padded with
zero bytes.

Null characters are prohibited in usernames.

## Storage Layout

Records are stored as a contiguous sequence of
fixed-length binary records.

    +----------+----------+----------+
    | Record 0 | Record 1 | Record 2 |
    +----------+----------+----------+
    0          36         72         108

Physical offsets are calculated using:

    offset = row_index * ROW_SIZE

Record count is calculated using:

    row_count = file_size // ROW_SIZE

A file size that is not divisible by ROW_SIZE is invalid.

No file headers or page metadata are currently used.

## Validation Layers

| Layer | Responsibility |
| --- | --- |
| Parser | Command grammar and input conversion |
| Row | Logical field types and constraints |
| Table | Primary-key uniqueness |
| Serialization | Physical record-format constraints |
| Deserialization | Binary record validation |
| Storage | File operations and file-size validation |

Persistent record constraints are narrower than the
logical in-memory schema.

## Exception Hierarchy

    Exception
        DatabaseError
            ParseError
            DuplicateIDError
            ValidationError
            SerializationError
            DeserializationError
            StorageError

Expected database command errors are handled by the REPL.

Database startup failures are handled by main() and
reported through standard error.

Unexpected programming exceptions are allowed to
propagate for debugging.

KeyboardInterrupt and EOFError are handled while
waiting for terminal input.

## Storage Failure Handling

Serialization errors occur before file modification.

The table remains available after these errors.

A storage failure during insertion may leave the file
in an uncertain state.

The table becomes unavailable to prevent additional
operations based on potentially inconsistent state.

Reopening reloads and validates the file but does not
automatically repair corruption.

## Persistence Guarantees

Successful persistent insertions are normally available
after orderly application termination and restart.

The current engine does not implement explicit disk
synchronization, transactional rollback, crash recovery,
or concurrent database file access coordination.

## Complexity

For n existing records, under the current fixed-size
record representation:

| Operation | Time Complexity |
| --- | --- |
| Duplicate-ID lookup | O(n) |
| INSERT | O(n) |
| SELECT all | O(n) |
| Physical record address calculation | O(1) |
| Physical indexed record read | O(1) record I/O |
| Sequential file scan | O(n) |
| Persistent table initialization | O(n²) |
| Python list append alone | Amortized O(1) |

Persistent table initialization has quadratic complexity
because uniqueness is checked using linear searches
for each loaded record.

These estimates describe algorithmic work rather than
actual operating system or storage-device latency.

Memory consumption is O(n) because all records are
maintained in process memory.

## Architectural Decisions

- Python is used for educational clarity.
- Components are separated by responsibility.
- Dependencies are injected through constructors.
- Row objects are immutable.
- Persistent storage is optional.
- Physical and logical record representations are separate.
- Runtime dependencies are limited to the standard library.
- Version reporting uses installed package metadata.

## Architecture Decision Records

- [ADR 0001: Use Python](adr/0001-use-python.md)
- [ADR 0002: Binary Record Format](adr/0002-binary-record-format.md)
- [ADR 0003: Persistent Storage](adr/0003-persistent-storage.md)

## Future Architecture

Future milestones will introduce:

- Database file headers and format versioning.
- Fixed-size database pages.
- Pager and page allocation.
- Cursor-based record traversal.
- Buffer pool management.
- B+ tree indexes.
- SQL parsing and relational operations.
- Query planning and optimization.
- Transactions and concurrency control.
- Crash recovery.