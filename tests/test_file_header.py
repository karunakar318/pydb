from dataclasses import FrozenInstanceError

import pytest

from pydb.errors import FileHeaderError
from pydb.file_header import (
    FORMAT_VERSION,
    HEADER_SIZE,
    MAGIC,
    METADATA_SIZE,
    PAGE_SIZE,
    RESERVED_SIZE,
    FileHeader,
    deserialize_header,
    serialize_header,
)
from pydb.row import Row
from pydb.serialization import serialize_row

EXPECTED_HEADER = (
    b"PYDB\x00PG\x00"
    b"\x01\x00\x00\x00"
    b"\x00\x10\x00\x00"
    b"\x00\x10\x00\x00"
    b"\x24\x00\x00\x00" + bytes(4072)
)


def test_header_constants():
    assert MAGIC == b"PYDB\x00PG\x00"
    assert FORMAT_VERSION == 1
    assert HEADER_SIZE == 4096
    assert PAGE_SIZE == 4096
    assert METADATA_SIZE == 24
    assert RESERVED_SIZE == 4072


def test_header_default_values():
    header = FileHeader()

    assert header.magic == MAGIC
    assert header.format_version == 1
    assert header.header_size == 4096
    assert header.page_size == 4096
    assert header.row_size == 36


def test_header_is_immutable():
    header = FileHeader()

    with pytest.raises(FrozenInstanceError):
        header.page_size = 8192


def test_serialize_header_exact_binary_layout():
    result = serialize_header(FileHeader())

    assert isinstance(result, bytes)
    assert len(result) == HEADER_SIZE
    assert result == EXPECTED_HEADER


def test_serialize_header_is_deterministic():
    first = serialize_header(FileHeader())
    second = serialize_header(FileHeader())

    assert first == second


def test_deserialize_header_from_exact_bytes():
    header = deserialize_header(EXPECTED_HEADER)

    assert isinstance(header, FileHeader)
    assert header.magic == MAGIC
    assert header.format_version == 1
    assert header.header_size == 4096
    assert header.page_size == 4096
    assert header.row_size == 36


def test_header_round_trip():
    original = FileHeader()

    data = serialize_header(original)
    restored = deserialize_header(data)

    assert restored == original
    assert restored is not original
    assert serialize_header(restored) == data


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("magic", b"INVALID!"),
        ("magic", bytearray(MAGIC)),
        ("magic", "PYDB"),
        ("format_version", 0),
        ("format_version", 2),
        ("format_version", True),
        ("format_version", 1.0),
        ("header_size", 4095),
        ("header_size", 4096.0),
        ("page_size", 8192),
        ("page_size", 4096.0),
        ("row_size", 35),
        ("row_size", 36.0),
    ],
)
def test_header_rejects_invalid_fields(field, value):
    with pytest.raises(FileHeaderError):
        FileHeader(**{field: value})


@pytest.mark.parametrize(
    ("offset", "replacement", "message"),
    [
        (
            0,
            b"X",
            "Invalid database magic number",
        ),
        (
            8,
            (2).to_bytes(4, "little"),
            "Unsupported format version",
        ),
        (
            12,
            (4095).to_bytes(4, "little"),
            "Unsupported header size",
        ),
        (
            16,
            (8192).to_bytes(4, "little"),
            "Unsupported page size",
        ),
        (
            20,
            (35).to_bytes(4, "little"),
            "Unsupported row size",
        ),
    ],
)
def test_deserialize_rejects_corrupted_metadata(
    offset,
    replacement,
    message,
):
    corrupted = bytearray(EXPECTED_HEADER)

    corrupted[offset : offset + len(replacement)] = replacement

    with pytest.raises(FileHeaderError, match=message):
        deserialize_header(bytes(corrupted))


@pytest.mark.parametrize(
    "length",
    [
        0,
        23,
        24,
        4095,
        4097,
    ],
)
def test_deserialize_rejects_invalid_header_length(length):
    with pytest.raises(
        FileHeaderError,
        match="Header must contain exactly",
    ):
        deserialize_header(bytes(length))


@pytest.mark.parametrize(
    "offset",
    [
        24,
        100,
        4095,
    ],
)
def test_deserialize_rejects_nonzero_reserved_bytes(offset):
    corrupted = bytearray(EXPECTED_HEADER)

    corrupted[offset] = 1

    with pytest.raises(
        FileHeaderError,
        match="Reserved header bytes must be zero",
    ):
        deserialize_header(bytes(corrupted))


def test_deserialize_rejects_legacy_record_data():
    user_id = int.from_bytes(b"PYDB", "little")

    record = serialize_row(Row(user_id, "karun"))

    legacy_data = (record * 114)[:HEADER_SIZE]

    assert len(legacy_data) == HEADER_SIZE
    assert legacy_data[:4] == b"PYDB"

    with pytest.raises(
        FileHeaderError,
        match="Invalid database magic number",
    ):
        deserialize_header(legacy_data)
