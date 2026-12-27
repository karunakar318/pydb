# ADR 0005: Fixed-Length Data Page Layout

## Status

Accepted

## Context

PyDB v0.2.0 stores fixed-length binary records directly
in database files.

The next milestone introduces page-based storage to
support physical page management, efficient record
addressing, and future buffer pool management.

A deterministic internal page layout is required
before implementing the page and pager components.

## Decision

PyDB will use densely packed fixed-length records
inside 4096-byte data pages.

Each data page consists of a 16-byte page header,
fixed-length record slots, and unused trailing bytes.

## Page Layout

| Field | Byte Offset | Size |
| --- | ---: | ---: |
| Page type | 0 | 4 bytes |
| Row count | 4 | 4 bytes |
| Reserved metadata | 8 | 8 bytes |
| Record slots | 16 | 4068 bytes |
| Unused trailing space | 4084 | 12 bytes |
| Total | | 4096 bytes |

## Page Header

The page header uses the following binary structure:

    Struct("<II8s")

All integer fields use unsigned 32-bit little-endian
encoding.

The initial supported page type is:

    DATA_PAGE_TYPE = 1

The row count represents the number of occupied
record slots.

Reserved metadata bytes must be zero.

## Page Capacity

Each serialized record occupies 36 bytes.

    PAGE_SIZE = 4096
    PAGE_HEADER_SIZE = 16
    ROW_SIZE = 36

    ROWS_PER_PAGE = (PAGE_SIZE - PAGE_HEADER_SIZE) // ROW_SIZE

A data page can contain a maximum of 113 records.

The remaining 12 bytes are unused.

## Record Organization

Records occupy consecutive slots beginning at slot zero.

For a page containing N records, occupied slot numbers
range from zero through N - 1.

The next available slot is identified by the row count.

Records must not span multiple pages.

Unoccupied record slots and trailing unused bytes
must contain zeros.

## Physical Addressing

The byte offset of a record within a page is:

    slot_offset = PAGE_HEADER_SIZE + slot_number * ROW_SIZE

Data page numbering begins at zero.

The database file header is excluded from data page
numbering.

The physical page offset within a database file is:

    page_offset = HEADER_SIZE + page_number * PAGE_SIZE

The absolute record offset is:

    absolute_offset = page_offset + slot_offset

For a densely packed sequence of pages where all
preceding pages are full:

    page_number = row_index // ROWS_PER_PAGE
    slot_number = row_index % ROWS_PER_PAGE

These calculations are independent of logical
primary-key values.

## Page Validation

A valid data page must satisfy the following:

- Page size is exactly 4096 bytes.
- Page type is supported.
- Row count is between zero and 113 inclusive.
- Reserved metadata bytes are zero.
- Occupied records satisfy the binary record format.
- Unoccupied record slots contain zeros.
- Trailing unused bytes contain zeros.

A zero-initialized byte buffer is not itself a valid
data page until its page header is initialized.

Insertion into a full page must be rejected without
modifying or resizing the page.

Record serialization must succeed before modifying
page contents or updating the row count.

## Alternatives Considered

### Bitmap-Based Fixed-Length Records

A bitmap can track individual slot occupancy and
allow reuse of slots after record deletion.

This requires additional metadata and slot
management complexity.

### Slotted Pages

A slot directory can support variable-length records,
record relocation, deletion and page compaction.

This provides greater flexibility but introduces
additional layout and management complexity.

## Consequences

Advantages:

- Deterministic page representation.
- Constant-time physical slot addressing.
- Simple append-only record organization.
- Straightforward page-level validation.
- Simplified future pager implementation.

Limitations:

- Fixed-length records only.
- Record deletion is not supported.
- Unoccupied space cannot contain arbitrary gaps.
- No page checksums.
- No transactional crash recovery.

## Future Considerations

Future milestones may introduce occupancy bitmaps,
slotted pages, additional page types, free-space
management, checksums and record compaction.

The existing v0.2.0 storage engine remains unchanged
until page-based storage integration is completed.
