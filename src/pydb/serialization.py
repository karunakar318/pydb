from typing import Final

from pydb.errors import (
    DeserializationError,
    SerializationError,
    ValidationError,
)
from pydb.row import Row

ID_SIZE: Final = 4
USERNAME_SIZE: Final = 32

ROW_SIZE: Final = ID_SIZE + USERNAME_SIZE

MAX_USER_ID: Final = (1 << (ID_SIZE * 8)) - 1

BYTE_ORDER: Final = "little"


def serialize_row(row: Row) -> bytes:
    if not 0 <= row.user_id <= MAX_USER_ID:
        raise SerializationError(f"ID must be between 0 and {MAX_USER_ID}")

    if "\x00" in row.username:
        raise SerializationError("Username cannot contain null characters")

    try:
        username_bytes = row.username.encode("utf-8")
    except UnicodeEncodeError as error:
        raise SerializationError(
            "Username must be valid UTF-8 encodable text"
        ) from error

    if len(username_bytes) > USERNAME_SIZE:
        raise SerializationError(f"Username cannot exceed {USERNAME_SIZE} bytes")

    id_bytes = row.user_id.to_bytes(
        ID_SIZE,
        BYTE_ORDER,
        signed=False,
    )

    padded_username = username_bytes.ljust(
        USERNAME_SIZE,
        b"\x00",
    )

    return id_bytes + padded_username


def deserialize_row(data: bytes) -> Row:
    if len(data) != ROW_SIZE:
        raise DeserializationError(
            f"Record must contain exactly {ROW_SIZE} bytes, received {len(data)}"
        )

    id_bytes = data[:ID_SIZE]
    username_bytes = data[ID_SIZE:ROW_SIZE]

    user_id = int.from_bytes(
        id_bytes,
        BYTE_ORDER,
        signed=False,
    )

    username_bytes = username_bytes.rstrip(b"\x00")

    if b"\x00" in username_bytes:
        raise DeserializationError("Username contains embedded null characters")

    try:
        username = username_bytes.decode("utf-8")
    except UnicodeDecodeError as error:
        raise DeserializationError("Username contains invalid UTF-8 data") from error

    try:
        return Row(user_id, username)
    except ValidationError as error:
        raise DeserializationError(f"Invalid record: {error}") from error
