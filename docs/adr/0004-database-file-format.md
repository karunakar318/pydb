# ADR 0004: Database File Header and Format Versioning

## Status

Accepted

## Context

PyDB v0.2.0 stores serialized records consecutively
without a database file header.

The current format does not identify the database engine,
storage format version, page size, or record size.

Page-based storage requires a structured and versioned
database file format.

## Decision

PyDB will introduce a fixed-size database file header
followed by fixed-size data pages.

The header region will occupy 4096 bytes.

The initial supported data page size will be 4096 bytes.

## File Layout

The database file consists of:

    +----------------------+
    | Database File Header |
    | 4096 bytes           |
    +----------------------+
    | Data Page 0          |
    | 4096 bytes           |
    +----------------------+
    | Data Page 1          |
    | 4096 bytes           |
    +----------------------+
    | Additional Pages     |
    +----------------------+

The database file header is not included in the
data page numbering.

## Header Layout

| Field | Offset | Size | Initial Value |
| --- | --- | --- | --- |
| Magic number | 0 | 8 bytes | b"PYDB\x00PG\x00" |
| Format version | 8 | 4 bytes | 1 |
| Header size | 12 | 4 bytes | 4096 |
| Page size | 16 | 4 bytes | 4096 |
| Record size | 20 | 4 bytes | 36 |
| Reserved space | 24 | 4072 bytes | Zero-filled |

The total header size is exactly 4096 bytes.

All integer fields use unsigned, 32-bit, little-endian
binary representation.

## Magic Number

The file begins with the following eight-byte sequence:

    b"PYDB\x00PG\x00"

Its hexadecimal representation is:

    5059444200504700

The magic number identifies the proposed PyDB
page-based file format.

A matching magic number does not guarantee that
the remaining database contents are valid.

## Format Versioning

The initial page-based file format version is 1.

The storage format version is independent of the
PyDB application release version.

Unsupported storage format versions must be rejected.

## Binary Encoding

The Python struct module will be used to encode and
decode the fixed-size metadata fields.

The metadata format string is:

    <8sIIII

The encoded metadata occupies exactly 24 bytes.

The remaining 4072 bytes are reserved.

Reserved bytes must be initialized to zero and
validated when reading format version 1.

## Page Addressing

Data pages use zero-based page numbers.

A page's physical file offset is calculated using:

    page_offset = HEADER_SIZE + page_number * PAGE_SIZE

The first data page begins at byte offset 4096.

## Page Count

The number of data pages is derived from the file size.

    data_size = file_size - HEADER_SIZE

    page_count = data_size // PAGE_SIZE

This calculation is only valid when the header is valid
and data_size is nonnegative and divisible by PAGE_SIZE.

The page count is not stored independently in the initial
header to avoid redundant metadata.

## Validation

A valid format version 1 database requires:

- A complete 4096-byte file header.
- The expected magic number.
- Supported format version 1.
- Header size equal to 4096 bytes.
- Page size equal to 4096 bytes.
- Record size equal to 36 bytes.
- All reserved header bytes equal to zero.
- A remaining file size divisible by the page size.

Invalid or unsupported files must be rejected without
modifying their existing contents.

These checks establish structural compatibility but
do not detect every possible form of corruption.

## Database Creation

A new database file will initially contain a valid
4096-byte header and zero data pages.

New files must be created without overwriting
existing files.

Existing empty files are not automatically initialized.

## Backward Compatibility

The new page-based format is incompatible with the
headerless record format used by PyDB v0.2.0.

Legacy database files must be rejected without
modification when opened by the future paged engine.

Automatic format migration is not included in this
milestone.

## Alternatives Considered

### Headerless Files

Rejected because files cannot reliably identify their
storage format or associated metadata.

### Small Fixed-Length Header

A smaller header would reduce overhead for empty and
small databases but would not naturally align the first
data page to a 4096-byte file offset.

### Variable-Length Header

A variable-length header would offer greater flexibility
but require additional metadata and validation complexity.

## Advantages

- Explicit database format identification.
- Independent storage format versioning.
- Predictable data page offsets.
- Page-aligned file layout.
- Detection of unsupported file formats.
- Reserved space for future extensions.

## Disadvantages

- 4096 bytes of metadata overhead for every database.
- Some metadata fields duplicate fixed format constants.
- Existing database files require explicit migration.
- Reserved space is initially unused.

## Future Considerations

Possible future additions include:

- File checksums.
- Database identifiers.
- Schema metadata.
- Free-page management metadata.
- Root page identifiers.
- Transaction and recovery metadata.

Individual data page headers, page types, and record
occupancy metadata will be designed separately.
