
# PyDB Architecture

## Overview

PyDB v0.1.0 is a single-process, single-table,
in-memory database engine.

The engine is organized into independent logical
components with clearly defined responsibilities.

## Components

| Module | Responsibility |
| --- | --- |
| __main__.py | Application initialization |
| repl.py | Interactive user interface |
| parser.py | Command parsing and validation |
| commands.py | Structured command representation |
| executor.py | Database operation execution |
| row.py | Record representation and validation |
| table.py | In-memory record storage |
| errors.py | Database exception hierarchy |

## Application Initialization

The main function creates a Table instance and injects
it into an Executor instance.

The Executor is then passed to the REPL.

This ensures that every command operates on the same
table throughout the database session.

## Command Execution Flow

User input
    -> REPL
    -> Parser
    -> Command object
    -> Executor
    -> Table

For SELECT operations, records are returned from the
Table to the Executor and subsequently to the REPL
for presentation.

## INSERT Execution

1. The REPL receives a command.
2. The parser validates and tokenizes the command.
3. An InsertCommand object is created.
4. The Executor constructs a Row object.
5. The Row validates its field values.
6. The Table checks primary-key uniqueness.
7. The record is appended to the internal list.
8. The REPL displays a success message.

## SELECT Execution

1. The parser produces a SelectCommand object.
2. The Executor calls Table.select_all().
3. The Table returns a shallow copy of its record list.
4. The Executor returns the result to the REPL.
5. The REPL formats and displays each record.

## Storage Model

Records are represented by immutable Python dataclasses.

The Table maintains a list of references to Row objects.

All records currently reside in the memory of the
running Python process.

No database files are created.

## Validation

Validation is distributed across three components:

- Parser: command structure and input conversion.
- Row: field types and record-level constraints.
- Table: primary-key uniqueness.

## Exception Hierarchy

Exception
    DatabaseError
        ParseError
        DuplicateIDError
        ValidationError

Expected database errors are handled by the REPL.

Unexpected programming exceptions are allowed to
propagate for debugging.

KeyboardInterrupt and EOFError are handled while
waiting for terminal input.

## Complexity

For n stored records:

| Operation | Time complexity |
| --- | --- |
| Duplicate-ID lookup | O(n) |
| INSERT | O(n) |
| SELECT all | O(n) |
| List append alone | Amortized O(1) |

## Architectural Decisions

- Python is used for educational clarity.
- Components are separated by responsibility.
- Dependencies are injected through constructors.
- Row objects are immutable.
- List-based storage is used before introducing indexes.
- Execution logic is separated from presentation.
- Runtime dependencies are limited to the standard library.

## Future Architecture

The current storage implementation will progressively
evolve to support:

- Binary record serialization
- Persistent database files
- Fixed-size database pages
- Page allocation and disk management
- Buffer pool management
- B+ tree indexes
- Query planning and execution
- Transaction management and recovery
