
# Buffer Pool Fundamentals

## Related Ticket

PYDB-041

## Objective

Understand database page caching, bounded memory management,
pin counts, replacement policies, dirty-page tracking and
page flushing before implementing the buffer pool manager.

## Existing Pager Behavior

PyDB v0.3.0 reconstructs a new Page object whenever
Pager.read_page() is called.

Repeated requests for the same page perform additional
file operations and produce independent Page objects.

The operating system may satisfy file reads through its
own page cache without accessing physical storage.

## Buffer Pool

A buffer pool maintains a bounded collection of database
pages in process memory.

A buffer frame holds a cached page and its associated
management metadata.

The database page cache is distinct from the operating
system page cache.

## Cache Hits and Misses

A cache hit occurs when a requested page is already
resident in the buffer pool.

A cache miss requires loading the page through Pager.

Cached pages can be shared by multiple components.

## Buffer Pool Capacity

The buffer pool limits the number of resident pages.

For fixed-size 4096-byte pages:

    payload_memory = capacity * PAGE_SIZE

Actual Python memory consumption includes additional
object and data structure overhead.

## Pin Counts

A pin count represents outstanding requests to use
a cached page.

Fetching a page increments its pin count.

Releasing a page decrements its pin count.

Only pages with a zero pin count are eligible for eviction.

Pin counts are explicitly maintained by the engine and
are distinct from Python reference counts.

Pinning does not provide synchronization or transaction
isolation.

## Replacement Policy

The experimental buffer pool uses Least Recently Used
replacement.

Pages are ordered according to their most recent fetch.

The eviction algorithm selects the least recently used
page whose pin count is zero.

If all cached pages are pinned, allocation of another
cache entry fails.

## Dirty Pages

A dirty page contains modifications that have not yet
been successfully written back to the database file.

Dirty-page metadata belongs to the in-memory buffer frame
rather than the serialized database page header.

Dirty marking must be coordinated with page modification.

The experimental implementation explicitly marks modified
pages as dirty.

## Page Flushing

Flushing writes a cached page through Pager.

The dirty flag is cleared only after a successful write.

Flushing does not by itself guarantee crash durability.

## Page Eviction

Eviction removes a page from the buffer pool without
deleting its backing database page.

A dirty victim must be successfully flushed before it
can be removed.

A clean victim can be removed without additional writes.

## Experimental Results

- Repeated Pager reads produced independent Page objects.
- Cached requests returned the same Page object.
- Shared modifications were visible through multiple references.
- Modified cached pages differed from their backing file.
- Explicit flushing synchronized the cached and file contents.
- Cache capacity was limited to three pages.
- Pinned pages were protected from eviction.
- Requests failed when all cached pages were pinned.
- OrderedDict maintained page access ordering.
- LRU selected the least recently fetched unpinned page.
- Dirty pages were successfully flushed before eviction.
- Modified records remained accessible after eviction.

## Architectural Implications

The BufferPoolManager will sit between logical storage
components and Pager.

Storage and Cursor will obtain cached pages through the
buffer pool rather than directly through Pager.

Buffer frames will maintain page identity, pin count
and dirty-page metadata.

Page guards or context managers may provide safer
page access and release semantics.

## Current Limitations

The experimental implementation:

- Requires explicit pin and unpin operations.
- Requires explicit dirty-page marking.
- Does not prevent access through stale Python references.
- Does not provide concurrency control.
- Does not provide transactional crash recovery.
- May evict a page before a subsequent page read fails.
- Does not strictly bound all Python object memory.

The existing PyDB engine remains unchanged.


