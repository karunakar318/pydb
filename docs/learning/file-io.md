# File I/O Fundamentals

## Related Ticket

PYDB-025

## Objective

Investigate binary file operations and operating system storage interfaces before implementing the persistent storage engine.

## File Representation

A database file is an ordered sequence of bytes interpreted according to the database's storage format.

PyDB uses fixed-length 36-byte records:

- User ID: 4 bytes.
- UTF-8 username and zero padding: 32 bytes.

## Python File Operations

- open(): Open a file and return a file object.
- read(): Read data from the current file position.
- write(): Write data through the file interface.
- seek(): Change the current file position.
- tell(): Report the current file position.
- close(): Release the open file resource.

Binary mode is required to preserve the exact representation of serialized records.

## File Descriptors

A file descriptor is a process-local integer identifying an open operating system resource.

Python file objects provide higher-level abstractions over these resources.

Low-level file operations are available through os.open(), os.read(), os.write(), os.lseek(), and os.close().

## Random Access

For a contiguous sequence of fixed-length records without a file header, the byte offset of a record is:

    offset = row_index * ROW_SIZE

A record can be retrieved by seeking to its offset and reading exactly ROW_SIZE bytes.

## Buffering

Python buffered file objects may temporarily hold writes in user-space memory.

The operating system may separately cache file data in kernel-managed RAM.

Python's I/O buffer, the operating system page cache, and a database buffer pool are distinct mechanisms.

## Synchronization

A successful write does not necessarily mean the data has reached persistent storage.

Python's flush() drains its pending output buffer.

The operating system's fsync() requests synchronization of file data and required metadata.

Actual crash durability depends on operating system, filesystem and storage device guarantees.

## Experimental Results

- Three serialized records occupied exactly 108 bytes.
- Records were successfully reconstructed after restarting the Python process.
- Individual records were retrieved using byte offsets.
- High-level and low-level file operations produced equivalent record values.
- A buffered three-byte write initially reported a file size of zero.
- Flushing the Python buffer updated the OS-visible file size to three bytes.
- File synchronization completed successfully.

## Architectural Implications

PyDB's initial persistent storage engine will use binary file operations and the existing serialization module.

Persistent storage responsibilities will be separated from command processing and logical record representation.

The initial implementation will not provide transactional crash recovery, concurrency control, checksums or complete durability guarantees.

These capabilities will be introduced in subsequent milestones.
