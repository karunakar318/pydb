from struct import Struct
from typing import Final

from pydb.errors import DeserializationError, PageError
from pydb.file_header import PAGE_SIZE
from pydb.row import Row
from pydb.serialization import (
    ROW_SIZE,
    deserialize_row,
    serialize_row,
)

DATA_PAGE_TYPE: Final = 1

PAGE_HEADER_STRUCT: Final = Struct("<II8s")

PAGE_HEADER_SIZE: Final = PAGE_HEADER_STRUCT.size

ROWS_PER_PAGE: Final = (PAGE_SIZE - PAGE_HEADER_SIZE) // ROW_SIZE

UNUSED_BYTES: Final = (PAGE_SIZE - PAGE_HEADER_SIZE) % ROW_SIZE


class Page:
    def __init__(self, data: bytes | None = None) -> None:
        if data is None:
            self._data = bytearray(PAGE_SIZE)

            PAGE_HEADER_STRUCT.pack_into(
                self._data,
                0,
                DATA_PAGE_TYPE,
                0,
                bytes(8),
            )
        else:
            self._data = bytearray(data)

        self._validate()

    def _validate(self) -> None:
        if len(self._data) != PAGE_SIZE:
            raise PageError(f"Page must contain exactly {PAGE_SIZE} bytes")

        page_type, row_count, reserved = PAGE_HEADER_STRUCT.unpack_from(self._data)

        if page_type != DATA_PAGE_TYPE:
            raise PageError(f"Unsupported page type: {page_type}")

        if not 0 <= row_count <= ROWS_PER_PAGE:
            raise PageError(f"Invalid row count: {row_count}")

        if any(reserved):
            raise PageError("Reserved page header bytes must be zero")

        for slot_number in range(row_count):
            offset = PAGE_HEADER_SIZE + slot_number * ROW_SIZE

            data = bytes(self._data[offset : offset + ROW_SIZE])

            try:
                deserialize_row(data)
            except DeserializationError as error:
                raise PageError(
                    f"Invalid record at slot {slot_number}: {error}"
                ) from error

        used_end = PAGE_HEADER_SIZE + row_count * ROW_SIZE

        if any(self._data[used_end:]):
            raise PageError("Unused page bytes must be zero")

    @property
    def page_type(self) -> int:
        return PAGE_HEADER_STRUCT.unpack_from(self._data)[0]

    @property
    def row_count(self) -> int:
        return PAGE_HEADER_STRUCT.unpack_from(self._data)[1]

    @property
    def remaining_slots(self) -> int:
        return ROWS_PER_PAGE - self.row_count

    @property
    def is_empty(self) -> bool:
        return self.row_count == 0

    @property
    def is_full(self) -> bool:
        return self.row_count == ROWS_PER_PAGE

    @classmethod
    def from_bytes(cls, data: bytes) -> Page:
        return cls(data)

    def to_bytes(self) -> bytes:
        return bytes(self._data)

    def _slot_offset(self, slot_number: int) -> int:
        return PAGE_HEADER_SIZE + slot_number * ROW_SIZE

    def _validate_slot_number(self, slot_number: int) -> None:
        if type(slot_number) is not int:
            raise PageError("Slot number must be an integer")

        if not 0 <= slot_number < self.row_count:
            raise PageError(f"Slot number out of range: {slot_number}")

    def append_row(self, row: Row) -> int:
        if self.is_full:
            raise PageError("Page is full")

        data = serialize_row(row)

        slot_number = self.row_count

        offset = self._slot_offset(slot_number)

        self._data[offset : offset + ROW_SIZE] = data

        PAGE_HEADER_STRUCT.pack_into(
            self._data,
            0,
            DATA_PAGE_TYPE,
            slot_number + 1,
            bytes(8),
        )

        return slot_number

    def read_row(self, slot_number: int) -> Row:
        self._validate_slot_number(slot_number)

        offset = self._slot_offset(slot_number)

        data = bytes(self._data[offset : offset + ROW_SIZE])

        try:
            return deserialize_row(data)

        except DeserializationError as error:
            raise PageError(f"Invalid record at slot {slot_number}: {error}") from error
