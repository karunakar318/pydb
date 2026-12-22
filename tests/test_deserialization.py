import pytest

from pydb.errors import DeserializationError, ValidationError
from pydb.row import Row
from pydb.serialization import (
    MAX_USER_ID,
    ROW_SIZE,
    USERNAME_SIZE,
    deserialize_row,
    serialize_row,
)


def test_deserialize_returns_row():
    data = serialize_row(Row(1, "karun"))

    result = deserialize_row(data)

    assert isinstance(result, Row)


def test_deserialize_exact_binary_record():
    data = b"\x00\x01\x00\x00" + b"karun" + bytes(27)

    assert deserialize_row(data) == Row(256, "karun")


@pytest.mark.parametrize(
    "user_id",
    [0, 1, 256, MAX_USER_ID],
)
def test_deserialize_id_boundaries(user_id):
    original = Row(user_id, "karun")

    assert deserialize_row(serialize_row(original)) == original


@pytest.mark.parametrize(
    "username",
    [
        "karun",
        "karun kumar",
        "a" * 32,
        "కరుణాకర్",
        "😀" * 8,
    ],
)
def test_deserialize_username_round_trip(username):
    original = Row(1, username)

    restored = deserialize_row(serialize_row(original))

    assert restored == original


def test_deserialize_preserves_spaces():
    original = Row(1, " karun ")

    restored = deserialize_row(serialize_row(original))

    assert restored.username == " karun "


@pytest.mark.parametrize("length", [0, 1, 35, 37, 72])
def test_deserialize_rejects_invalid_size(length):
    with pytest.raises(DeserializationError):
        deserialize_row(bytes(length))


def test_deserialize_rejects_invalid_utf8():
    data = bytes(4) + b"\xff" + bytes(31)

    with pytest.raises(DeserializationError) as error:
        deserialize_row(data)

    assert isinstance(
        error.value.__cause__,
        UnicodeDecodeError,
    )


@pytest.mark.parametrize(
    "username_bytes",
    [
        b"\x00karun",
        b"ka\x00run",
        b"karun\x00john",
    ],
)
def test_deserialize_rejects_embedded_null(username_bytes):
    data = bytes(4) + username_bytes.ljust(
        USERNAME_SIZE,
        b"\x00",
    )

    with pytest.raises(DeserializationError):
        deserialize_row(data)


@pytest.mark.parametrize(
    "username_bytes",
    [b"", b" ", b"   ", b"\t"],
)
def test_deserialize_rejects_empty_username(username_bytes):
    data = bytes(4) + username_bytes.ljust(
        USERNAME_SIZE,
        b"\x00",
    )

    with pytest.raises(DeserializationError) as error:
        deserialize_row(data)

    assert isinstance(
        error.value.__cause__,
        ValidationError,
    )


def test_deserialize_creates_new_object():
    original = Row(1, "karun")

    restored = deserialize_row(serialize_row(original))

    assert restored == original
    assert restored is not original


def test_multiple_record_round_trip():
    original = [
        Row(1, "karun"),
        Row(2, "shiva"),
        Row(3, "john"),
    ]

    data = b"".join(serialize_row(row) for row in original)

    restored = [
        deserialize_row(data[offset : offset + ROW_SIZE])
        for offset in range(0, len(data), ROW_SIZE)
    ]

    assert len(data) == 108
    assert restored == original


def test_binary_round_trip():
    data = b"\x00\x01\x00\x00" + b"karun" + bytes(27)

    assert serialize_row(deserialize_row(data)) == data
