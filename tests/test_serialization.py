import pytest

from pydb.errors import SerializationError
from pydb.row import Row
from pydb.serialization import (
    ID_SIZE,
    MAX_USER_ID,
    ROW_SIZE,
    USERNAME_SIZE,
    serialize_row,
)


def test_serialize_returns_bytes():
    row = Row(1, "karun")

    result = serialize_row(row)

    assert isinstance(result, bytes)


def test_serialize_returns_fixed_size():
    row = Row(1, "karun")

    result = serialize_row(row)

    assert len(result) == 36


def test_serialize_exact_binary_representation():
    row = Row(256, "karun")

    expected = b"\x00\x01\x00\x00" + b"karun" + b"\x00" * 27

    assert serialize_row(row) == expected


def test_serialize_little_endian_id():
    row = Row(0x12345678, "karun")

    result = serialize_row(row)

    assert result[:ID_SIZE] == b"\x78\x56\x34\x12"


def test_serialize_username_padding():
    row = Row(1, "karun")

    result = serialize_row(row)

    assert result[ID_SIZE:] == b"karun" + b"\x00" * 27


@pytest.mark.parametrize(
    "user_id",
    [0, 1, MAX_USER_ID - 1, MAX_USER_ID],
)
def test_serialize_valid_id_boundaries(user_id):
    row = Row(user_id, "karun")

    result = serialize_row(row)

    restored_id = int.from_bytes(
        result[:ID_SIZE],
        "little",
    )

    assert restored_id == user_id


def test_serialize_rejects_id_overflow():
    row = Row(MAX_USER_ID + 1, "karun")

    with pytest.raises(SerializationError):
        serialize_row(row)


@pytest.mark.parametrize("length", [31, 32])
def test_serialize_valid_username_boundaries(length):
    row = Row(1, "a" * length)

    result = serialize_row(row)

    assert len(result) == ROW_SIZE

    assert result[ID_SIZE:] == (b"a" * length + b"\x00" * (USERNAME_SIZE - length))


def test_serialize_rejects_oversized_username():
    row = Row(1, "a" * 33)

    with pytest.raises(SerializationError):
        serialize_row(row)


def test_serialize_unicode_username():
    row = Row(1, "కరుణాకర్")

    result = serialize_row(row)

    expected = row.username.encode("utf-8")

    assert len(result) == ROW_SIZE
    assert result[ID_SIZE:].rstrip(b"\x00") == expected


def test_serialize_accepts_32_byte_unicode_username():
    row = Row(1, "😀" * 8)

    result = serialize_row(row)

    assert len(result) == ROW_SIZE
    assert result[ID_SIZE:] == row.username.encode("utf-8")


def test_serialize_rejects_oversized_unicode_username():
    row = Row(1, "😀" * 9)

    with pytest.raises(SerializationError):
        serialize_row(row)


@pytest.mark.parametrize(
    "username",
    ["\x00karun", "ka\x00run", "karun\x00"],
)
def test_serialize_rejects_null_characters(username):
    row = Row(1, username)

    with pytest.raises(SerializationError):
        serialize_row(row)


def test_serialize_rejects_invalid_unicode():
    row = Row(1, "\ud800")

    with pytest.raises(SerializationError) as error:
        serialize_row(row)

    assert isinstance(
        error.value.__cause__,
        UnicodeEncodeError,
    )


def test_serialize_is_deterministic():
    row1 = Row(1, "karun")
    row2 = Row(1, "karun")

    assert serialize_row(row1) == serialize_row(row2)


def test_serialize_does_not_modify_row():
    row = Row(1, "karun")

    serialize_row(row)

    assert row.user_id == 1
    assert row.username == "karun"
