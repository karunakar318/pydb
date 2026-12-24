# Changelog

All notable changes to PyDB will be documented here.

## [0.2.0]

### Added

- Fixed-length 36-byte binary record format.
- Unsigned 32-bit little-endian user ID encoding.
- UTF-8 username encoding with zero padding.
- Binary serialization and deserialization.
- Persistent file-based storage engine.
- Sequential and random-access record retrieval.
- Database file size and record validation.
- Optional persistent storage dependency in Table.
- Record reconstruction during database initialization.
- Primary-key uniqueness validation across sessions.
- Command-line database path selection.
- In-memory and persistent operating modes.
- Command-line version reporting.
- Storage, serialization, and deserialization exceptions.
- Persistent storage integration tests.
- Fault-injection tests for uncertain storage writes.
- Architecture decision records for persistent storage.
- Binary file I/O learning documentation.

### Changed

- Integrated the persistent storage engine with Table.
- Persistent insertion writes the binary record before
  updating the in-memory collection.
- Centralized runtime version reporting through installed
  package metadata.
- Improved application startup error handling.
- Expanded automated test coverage from 65 to 161 tests.

### Known Limitations

- All records are loaded into memory during startup.
- Single active session per database file.
- Linear primary-key duplicate searches.
- Fixed schema and fixed-length record format.
- No database file headers or format versioning.
- No page management or buffer pool.
- No indexing or query optimization.
- No transactional rollback or crash recovery.
- No concurrency control or explicit crash-durability guarantee.

## [0.1.0]

### Added

- Python project infrastructure and packaging.
- Interactive database REPL.
- INSERT and SELECT command parsing.
- Structured command models.
- Immutable record representation.
- In-memory table storage.
- Primary-key uniqueness enforcement.
- INSERT and SELECT execution engine.
- Record-level schema validation.
- Custom database exception hierarchy.
- Graceful terminal interruption handling.
- Unit and integration test suite.
- Process-level end-to-end tests.
- Architecture and usage documentation.

### Known Limitations

- No persistent storage.
- Single table with a fixed schema.
- Limited command grammar.
- Full-table SELECT only.
- No indexing or query optimization.
- No transaction management or recovery.
