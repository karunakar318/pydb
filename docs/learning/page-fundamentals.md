# Database Page Fundamentals

## Related Ticket

PYDB-031

## Objective

Understand database page representation, physical record
addressing, page-level file operations, and dirty pages
before implementing page-based storage.

## Page Representation

A database page is a fixed-size block of bytes managed
as a unit of storage and I/O.

A page can be represented in Python using a bytearray.

The experimental page size is 4096 bytes.

Database pages are logical storage units and are distinct
from operating system virtual memory pages.

## Record Capacity

PyDB uses fixed-length 36-byte serialized records.

For a hypothetical page without a page header:

    PAGE_SIZE = 4096
    ROW_SIZE = 36
    ROWS_PER_PAGE = PAGE_SIZE // ROW_SIZE

A page contains 113 record slots with 28 unused bytes.

The actual capacity may change when page metadata
is introduced.

## Record Addressing

For densely packed fixed-length records:

    page_number = row_index // ROWS_PER_PAGE

    slot_number = row_index % ROWS_PER_PAGE

    slot_offset = slot_number * ROW_SIZE

For a headerless database file:

    page_offset = page_number * PAGE_SIZE

    absolute_offset = page_offset + slot_offset

A physical record index is independent of its logical
primary-key value.

These formulas will require adjustment when file headers
or page headers are introduced.

## Page Input and Output

An individual page can be loaded by seeking to its
calculated file offset and reading PAGE_SIZE bytes.

A modified page can be written back to the same position
without increasing the file size.

Page reads must validate the length of returned data.

A zero-length result may indicate end of file.
A partial result may indicate an incomplete page.

## Dirty Pages

A dirty page has been modified in memory but has not
yet been written back to its backing file.

Modifying a Python bytearray does not automatically
modify the database file.

Page write-back updates the backing file but does not
by itself establish transactional crash durability.

## Experimental Results

- Created zero-initialized 4096-byte pages in memory.
- Stored and retrieved serialized records through slots.
- Calculated page numbers and slot numbers.
- Wrote two pages occupying exactly 8192 bytes.
- Loaded an individual page using its physical offset.
- Calculated record index 114 at absolute offset 4132.
- Modified a page in memory without modifying the file.
- Wrote the modified page back to its original position.
- Verified that the file size remained unchanged.
- Confirmed that reading beyond the available pages
  returned an empty byte sequence.

## Architectural Implications

The future pager will coordinate physical page reads,
writes, and allocation.

Page occupancy metadata will be required to distinguish
stored records from unused record slots.

A future buffer pool manager will coordinate cached
pages, dirty-page tracking, and eviction.

## Current Limitations

The experimental layout does not define:

- Database file headers.
- Page headers.
- Page types.
- Record occupancy metadata.
- Page allocation policies.
- Checksums.
- Buffer pool management.
- Concurrency control.
- Crash recovery.

The existing PyDB v0.2.0 storage format remains unchanged.

