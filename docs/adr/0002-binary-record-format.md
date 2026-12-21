

# ADR-0002: Fixed-Length Binary Record Format

## Status

Accepted

## Context

PyDB currently stores records as Python objects
inside process memory.

Persistent storage requires a deterministic binary
representation that can be written to and read
from database files.

Variable-length records improve storage efficiency
but introduce additional record-boundary and
storage-management complexity.

## Decision

PyDB will initially use fixed-length records
of 36 bytes.

### Record Layout

| Field | Offset | Size |
| --- | --- | --- |
| user_id | 0 | 4 bytes |
| username | 4 | 32 bytes |

### Encoding Rules

- IDs are unsigned 32-bit integers.
- Valid IDs range from 0 to 4294967295.
- Integers use little-endian byte ordering.
- Usernames use UTF-8 encoding.
- Usernames must occupy at most 32 encoded bytes.
- Empty and whitespace-only usernames are invalid.
- Null characters are prohibited in usernames.
- Unused username bytes are padded with zeros.
- Oversized values are rejected, not truncated.

## Alternatives Considered

- Variable-length records with length prefixes.
- Delimiter-based record formats.
- Offset-based record formats.

## Advantages

- Predictable record size.
- Simple record-boundary calculation.
- Straightforward serialization and deserialization.
- Simplified future page management.
- Suitable for incremental educational development.

## Disadvantages

- Storage wasted through padding.
- Limited username capacity.
- Fixed integer range.
- Schema changes may require a new storage format.

## Future Considerations

Variable-length records and slotted pages
may be introduced in later milestones.

The database file format and its versioning
mechanism will be designed separately.

# ADR 0002: Fixed-Length Binary Record Format

## Status

Accepted

## Context

PyDB v0.1.0 stores records as Python Row objects in memory.

To support persistent storage, records must be converted into a deterministic binary representation that can be written to and reconstructed from files.

## Decision

PyDB will initially use a fixed-length binary record format of 36 bytes.

Each record consists of:

| Field | Offset | Size | Representation |
|---|---:|---:|---|
| User ID | 0 | 4 bytes | Unsigned little-endian integer |
| Username | 4 | 32 bytes | UTF-8 encoded text with zero padding |
| Total | | 36 bytes | |

### User ID constraints

- Must be an integer.
- Boolean values are not permitted.
- Minimum value: 0.
- Maximum value: 4,294,967,295.

### Username constraints

- Must be a non-empty, non-whitespace string.
- Must be valid UTF-8 encodable text.
- Maximum encoded length: 32 bytes.
- Null characters are not permitted.
- Shorter usernames are padded with zero bytes.
- Oversized usernames are rejected rather than truncated.

### Byte order

All user IDs are stored using explicit little-endian byte order, independently of the host machine's native byte order.

### Serialization

Serialization converts a Row object into exactly 36 bytes.

### Deserialization

Deserialization reconstructs a Row object from a valid 36-byte binary record.

Invalid binary records must be rejected.

## Alternatives Considered

### JSON

Advantages:

- Human-readable.
- Easy to inspect and debug.

Disadvantages:

- Variable-length records.
- Additional storage overhead.
- Direct record offset calculations are more difficult.

### Variable-length binary records

Advantages:

- Better storage efficiency for short usernames.
- Greater flexibility.

Disadvantages:

- More complicated record location and boundary management.
- Additional metadata required.

### Fixed-length binary records

Advantages:

- Predictable record size.
- Simple byte offset calculations.
- Straightforward page organization.
- Deterministic binary representation.

Disadvantages:

- Unused padding space.
- Restricted field sizes.
- Schema changes may require storage format migration.

## Consequences

The storage engine can calculate record offsets directly using:

    offset = row_index * ROW_SIZE

A future 4,096-byte page without additional metadata can contain 113 records, with 28 bytes remaining.

This decision simplifies the initial storage engine implementation. More advanced record layouts may be introduced in future versions.

The current record format does not yet define file headers, page headers, format versioning, checksums, or crash recovery mechanisms.