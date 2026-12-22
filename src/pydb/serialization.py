from typing import Final

from pydb.errors import SerializationError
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
