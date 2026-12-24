from dataclasses import dataclass
from struct import Struct
from typing import Final

from pydb.errors import FileHeaderError
from pydb.serialization import ROW_SIZE

MAGIC: Final = b"PYDB\x00PG\x00"

FORMAT_VERSION: Final = 1

HEADER_SIZE: Final = 4096
PAGE_SIZE: Final = 4096

HEADER_STRUCT: Final = Struct("<8sIIII")

METADATA_SIZE: Final = HEADER_STRUCT.size

RESERVED_SIZE: Final = HEADER_SIZE - METADATA_SIZE


@dataclass(frozen=True)
class FileHeader:
    magic: bytes = MAGIC
    format_version: int = FORMAT_VERSION
    header_size: int = HEADER_SIZE
    page_size: int = PAGE_SIZE
    row_size: int = ROW_SIZE

    def __post_init__(self) -> None:
        if type(self.magic) is not bytes or self.magic != MAGIC:
            raise FileHeaderError("Invalid database magic number")

        if (
            type(self.format_version) is not int
            or self.format_version != FORMAT_VERSION
        ):
            raise FileHeaderError(f"Unsupported format version: {self.format_version}")

        if type(self.header_size) is not int or self.header_size != HEADER_SIZE:
            raise FileHeaderError(f"Unsupported header size: {self.header_size}")

        if type(self.page_size) is not int or self.page_size != PAGE_SIZE:
            raise FileHeaderError(f"Unsupported page size: {self.page_size}")

        if type(self.row_size) is not int or self.row_size != ROW_SIZE:
            raise FileHeaderError(f"Unsupported row size: {self.row_size}")


def serialize_header(header: FileHeader) -> bytes:
    metadata = HEADER_STRUCT.pack(
        header.magic,
        header.format_version,
        header.header_size,
        header.page_size,
        header.row_size,
    )

    return metadata.ljust(HEADER_SIZE, b"\x00")


def deserialize_header(data: bytes) -> FileHeader:
    if len(data) != HEADER_SIZE:
        raise FileHeaderError(
            f"Header must contain exactly {HEADER_SIZE} bytes, received {len(data)}"
        )

    (
        magic,
        format_version,
        header_size,
        page_size,
        row_size,
    ) = HEADER_STRUCT.unpack_from(data)

    header = FileHeader(
        magic=magic,
        format_version=format_version,
        header_size=header_size,
        page_size=page_size,
        row_size=row_size,
    )

    if any(data[METADATA_SIZE:]):
        raise FileHeaderError("Reserved header bytes must be zero")

    return header
