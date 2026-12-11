
# ADR-0001: Use Python as the Implementation Language

## Status

Accepted

## Date

2026-12-11

## Context

PyDB is an educational database engine intended to develop a deep
understanding of database internals and software engineering.

Low-level programming languages introduce additional complexity
related to pointers, memory management, and compilation.

The primary objective is to understand database architecture
before focusing on low-level implementation and optimization.

## Alternatives Considered

### C

- Direct control over memory.
- High performance potential.
- Greater implementation complexity.

### Java

- Strong static typing.
- Managed memory.
- More verbose implementation.

### Python

- Readable syntax.
- Rapid development.
- Extensive standard library.
- Less direct control over memory management.

## Decision

Use Python 3.14 as the primary implementation language.

Implement database internals ourselves without relying on
existing database engines.

## Positive Consequences

- Greater focus on database concepts.
- Faster experimentation.
- Easier debugging and implementation.
- Reduced language-related complexity.

## Negative Consequences

- Lower performance potential for CPU-intensive operations.
- Less direct control over memory layout.
- Python runtime overhead.

## Future Considerations

Performance-critical components may eventually be implemented
in lower-level languages after their behavior is understood
and measured.
