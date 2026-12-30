# PyDB Architecture

## Overview

PyDB v0.3.0 is a single-process, single-table database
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
| storage.py | Page-based record storage coordination |
| file_header.py | Database file metadata and validation |
| page.py | Data page representation and record slots |
| pager.py | Physical page I/O and allocation |
| cursor.py | Sequential record traversal |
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

In persistent mode, Storage initializes a Pager, which
creates or validates the database file header.

Table initialization calls Storage.read_all(), which
uses Cursor to traverse existing records across pages.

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
8. In persistent mode, Storage obtains the last data page
   or allocates a new page when necessary.
9. Page serializes the record, writes it into the next
   available slot, and updates the page row count.
10. Pager writes the modified page to the database file.
11. The Table appends the Row to its in-memory collection.
12. The REPL displays a success message.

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

## Storage Architecture

Storage coordinates physical record operations using
Pager, Page and Cursor.

    Table
        -> Storage
            -> Pager
            -> Cursor -> Pager

Pager reads and writes Page objects using the database
file. Page uses the serialization module to encode
and decode individual records.

### Database File Layout

Each database file consists of a 4096-byte file header
followed by zero or more 4096-byte data pages.

    [File Header][Page 0][Page 1][Page 2]...

The file header contains:

| Field | Offset | Size |
| --- | ---: | ---: |
| Magic number | 0 | 8 bytes |
| Format version | 8 | 4 bytes |
| Header size | 12 | 4 bytes |
| Page size | 16 | 4 bytes |
| Row size | 20 | 4 bytes |
| Reserved bytes | 24 | 4072 bytes |

The database format version is independent of the
application version.

The current database format version is 1.

### Data Page Layout

| Field | Offset | Size |
| --- | ---: | ---: |
| Page type | 0 | 4 bytes |
| Row count | 4 | 4 bytes |
| Reserved metadata | 8 | 8 bytes |
| Record slots | 16 | 4068 bytes |
| Unused trailing space | 4084 | 12 bytes |

Each data page supports 113 fixed-length records.

Records occupy consecutive slots beginning at slot zero.

### Physical Addressing

The physical page offset is calculated using:

    page_offset = HEADER_SIZE + page_number * PAGE_SIZE

The record offset within a page is:

    slot_offset = PAGE_HEADER_SIZE + slot_number * ROW_SIZE

The absolute record offset is:

    absolute_offset = page_offset + slot_offset

The number of allocated data pages is:

    page_count = (file_size - HEADER_SIZE) // PAGE_SIZE

The total row count is the sum of row counts from
all data pages.

### Pager

Pager is responsible for:

- Creating and validating database files.
- Allocating initialized data pages.
- Calculating physical page offsets.
- Reading and validating pages.
- Writing modified pages to disk.

Pager does not currently maintain a shared page cache.

### Cursor

Cursor maintains a current page and record slot.

It supports sequential record traversal, movement
across page boundaries and skipping empty pages.

Storage.read_all() uses Cursor to reconstruct records
during persistent table initialization.

SELECT currently reads the Table's in-memory collection.
It does not initiate a new cursor-based disk scan.

### Record Allocation

Storage appends records to the last data page.

If no page exists or the last page is full,
Storage allocates a new page.

Serialization must succeed before a new page is
allocated or an existing page is modified.

### Format Compatibility

PyDB v0.2.0 used a headerless contiguous record format.

PyDB v0.3.0 introduces an incompatible page-based format.

Legacy database files are rejected without modification.
Automatic migration is not supported.

## Validation Layers

| Layer | Responsibility |
| --- | --- |
| Parser | Command grammar and input conversion |
| Row | Logical field types and constraints |
| Table | Primary-key uniqueness |
| Serialization | Physical record-format constraints |
| Deserialization | Binary record validation |
| FileHeader | File format metadata and compatibility |
| Page | Page layout, record slots and occupied records |
| Pager | File validation, page addressing and physical I/O |
| Cursor | Sequential record traversal |
| Storage | Record-level storage coordination |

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
            FileHeaderError
            PageError
            PagerError
            CursorError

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

Let n represent the number of records and p represent
the number of allocated data pages.

| Operation | Time Complexity |
| --- | --- |
| Duplicate-ID lookup | O(n) |
| Table INSERT | O(n) |
| SELECT all | O(n) |
| Physical page address calculation | O(1) |
| Record slot address calculation | O(1) |
| Storage append | O(1) page operations |
| Storage row count | O(p) |
| Storage read by record index | O(p) worst case |
| Sequential storage scan | O(p + n) |
| Persistent table initialization | O(p + n²) |
| Python list append alone | Amortized O(1) |

Storage reads pages to determine their occupied record
counts. Index-based record retrieval supports empty
and partially occupied pages.

Page sizes and record capacities are fixed. Complexity
estimates describe algorithmic work rather than actual
operating system or storage-device latency.

Persistent table initialization has quadratic record
processing complexity because primary-key uniqueness
is checked using linear searches.

Memory consumption remains O(n) because Table maintains
all records in process memory.

Cursor retains one current data page at a time,
but Storage.read_all() materializes the complete result.

## Architectural Decisions

- Python is used for educational clarity.
- Components are separated by responsibility.
- Dependencies are injected through constructors.
- Row objects are immutable.
- Persistent storage is optional.
- Physical and logical record representations are separate.
- Runtime dependencies are limited to the standard library.
- Version reporting uses installed package metadata.
- Database files have explicit format versioning.
- Pages are the unit of physical storage management.
- Cursor traversal is separated from physical page I/O.

## Architecture Decision Records

- [ADR 0001: Use Python](adr/0001-use-python.md)
- [ADR 0002: Binary Record Format](adr/0002-binary-record-format.md)
- [ADR 0003: Persistent Storage](adr/0003-persistent-storage.md)
- [ADR 0004: Database File Format](adr/0004-database-file-format.md)
- [ADR 0005: Data Page Layout](adr/0005-data-page-layout.md)

## Future Architecture

Future milestones will introduce:

- Buffer pool management.
- Dirty-page tracking and page eviction.
- On-demand record retrieval.
- Cursor-based query execution.
- B+ tree indexes.
- SQL parsing and relational operations.
- Query planning and optimization.
- Transactions and concurrency control.
- Crash recovery.
