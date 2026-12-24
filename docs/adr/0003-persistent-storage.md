# ADR 0003: Persistent Storage Integration

## Status

Accepted

## Context

PyDB v0.1.0 stores records as Python Row objects
in process memory.

Records are lost when the database process terminates.

PyDB now provides fixed-length binary serialization,
deserialization, and a file-based storage engine.

These components must be integrated with the logical
table and application initialization layers.

## Decision

PyDB will support two operating modes:

- In-memory mode: pydb
- Persistent mode: pydb <database_path>

The Table class accepts an optional Storage dependency.

## Responsibilities

### Table

- Manages logical records.
- Enforces primary-key uniqueness.
- Maintains an in-memory collection of records.
- Loads existing records during initialization.
- Coordinates persistent insertion.
- Prevents operations following uncertain storage failures.

### Storage

- Creates and opens database files.
- Reads and appends binary records.
- Validates database file size.
- Calculates physical record offsets.
- Handles operating system file errors.

### Serialization

- Converts Row objects to fixed-length binary records.
- Reconstructs Row objects from binary records.
- Enforces physical record-format constraints.

### Application Entry Point

- Parses command-line arguments.
- Selects the database operating mode.
- Initializes storage, table, executor, and REPL.
- Handles database startup failures.

## Initialization

In persistent mode, existing records are read from the
database file and reconstructed as Row objects.

Primary-key uniqueness is checked during initialization.

Loading existing records must not append them back
to the database file.

An invalid database file prevents application startup.

## Insert Operation

Persistent insertion follows this sequence:

1. Verify table availability.
2. Check primary-key uniqueness.
3. Serialize the record.
4. Append the record to the database file.
5. Append the record to the in-memory collection.

In-memory insertion skips the persistent storage steps.

## Error Handling

Serialization failures occur before file modification
and do not make the table unavailable.

A storage failure during insertion may leave the file
in an uncertain state.

The table becomes unavailable following such a failure
to prevent further operations using potentially
inconsistent state.

Reopening the database reloads and validates the file,
but does not automatically repair corruption.

Startup errors are reported through standard error
and return a nonzero process exit code.

## Alternatives Considered

### Required Persistent Storage

All tables would require a database file.

This was rejected to preserve in-memory functionality
and allow isolated logical table testing.

### Direct File-Based Record Access

Records would be retrieved directly from disk rather
than maintaining an in-memory collection.

This requires additional storage access strategies
and will be considered in later milestones.

## Advantages

- Separation of logical and physical storage concerns.
- Backward compatibility with in-memory databases.
- Persistence across normal application restarts.
- Simple initialization and insertion behavior.
- Improved testability through dependency injection.

## Limitations

- All records are loaded into memory during startup.
- Duplicate ID checks use linear searches.
- Startup duplicate validation has quadratic complexity.
- Persistent mode imposes physical record-size constraints
  that are not imposed in in-memory mode.
- Only single-session database file access is supported.
- Concurrent access is not coordinated.
- Database files do not contain format headers.
- No page-based storage or buffer pool management.
- No transactional rollback or crash recovery.
- No explicit disk synchronization guarantee.
- Corrupted files are detected in supported cases,
  but are not automatically repaired.

## Future Considerations

Future milestones will introduce database file headers,
page-based storage, cursors, buffer pool management,
indexing, concurrency control, and crash recovery.
