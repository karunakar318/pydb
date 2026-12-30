# Changelog

All notable changes to PyDB will be documented here.

## [0.3.0]

### Added

- Versioned 4096-byte database file header.
- Database format identification and validation.
- Fixed-size 4096-byte data pages.
- Fixed-length record slot management.
- Page header and occupancy metadata.
- Physical page allocation, reading and writing.
- Automatic page allocation when the current page is full.
- Cursor-based sequential record traversal.
- Record retrieval across multiple pages.
- Page-level corruption detection.
- FileHeaderError, PageError, PagerError and CursorError.
- Database page design and learning documentation.

### Changed

- Replaced contiguous binary record storage with page-based
  storage.
- Integrated Pager, Page and Cursor with Storage.
- Updated persistent storage validation and exception handling.
- Preserved existing Table and CLI interfaces.
- Expanded automated test coverage from 161 to 374 tests.

### Breaking Changes

- Database files created by v0.2.0 are incompatible with
  the new page-based file format.
- Legacy database files are rejected without modification.
- Automatic database migration is not supported.

### Known Limitations

- All records are still loaded into memory during startup.
- Linear primary-key duplicate searches.
- Fixed-length records and append-only storage.
- No buffer pool management or page eviction.
- No indexing or query optimization.
- No transactions, concurrency control or crash recovery.
- No explicit crash-durability guarantee.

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
