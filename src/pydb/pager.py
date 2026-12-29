from os import SEEK_END
from pathlib import Path
from typing import BinaryIO

from pydb.errors import FileHeaderError, PageError, PagerError
from pydb.file_header import (
    HEADER_SIZE,
    PAGE_SIZE,
    FileHeader,
    deserialize_header,
    serialize_header,
)
from pydb.page import Page


class Pager:
    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)

        self._initialize_file()

        self.page_count()

    def _initialize_file(self) -> None:
        try:
            with self._path.open("xb") as file:
                data = serialize_header(FileHeader())

                written = file.write(data)

                if written != HEADER_SIZE:
                    raise PagerError(
                        f"Incomplete header write: {written} of {HEADER_SIZE} bytes"
                    )

        except FileExistsError:
            pass

        except OSError as error:
            raise PagerError(
                f"Cannot initialize database file: {self._path}"
            ) from error

    def _validate_file(self, file: BinaryIO) -> int:
        file.seek(0)

        header_data = file.read(HEADER_SIZE)

        try:
            deserialize_header(header_data)

        except FileHeaderError as error:
            raise PagerError(f"Invalid database file header: {error}") from error

        file_size = file.seek(0, SEEK_END)

        data_size = file_size - HEADER_SIZE

        if data_size < 0 or data_size % PAGE_SIZE != 0:
            raise PagerError(f"Invalid database file size: {file_size} bytes")

        return data_size // PAGE_SIZE

    def page_count(self) -> int:
        try:
            with self._path.open("rb") as file:
                return self._validate_file(file)

        except OSError as error:
            raise PagerError(f"Cannot access database file: {self._path}") from error

    def _page_offset(self, page_number: int) -> int:
        return HEADER_SIZE + page_number * PAGE_SIZE

    def _validate_page_number(
        self,
        page_number: int,
        page_count: int,
    ) -> None:
        if type(page_number) is not int:
            raise PagerError("Page number must be an integer")

        if not 0 <= page_number < page_count:
            raise PagerError(f"Page number out of range: {page_number}")

    def allocate_page(self) -> int:
        data = Page().to_bytes()

        try:
            with self._path.open("r+b") as file:
                page_number = self._validate_file(file)

                offset = self._page_offset(page_number)

                file.seek(offset)

                written = file.write(data)

                if written != PAGE_SIZE:
                    raise PagerError(
                        f"Incomplete page write: {written} of {PAGE_SIZE} bytes"
                    )

        except OSError as error:
            raise PagerError(f"Cannot allocate page: {self._path}") from error

        return page_number

    def read_page(self, page_number: int) -> Page:
        try:
            with self._path.open("rb") as file:
                page_count = self._validate_file(file)

                self._validate_page_number(
                    page_number,
                    page_count,
                )

                offset = self._page_offset(page_number)

                file.seek(offset)

                data = file.read(PAGE_SIZE)

        except OSError as error:
            raise PagerError(f"Cannot read page: {page_number}") from error

        try:
            return Page.from_bytes(data)

        except PageError as error:
            raise PagerError(f"Invalid page {page_number}: {error}") from error

    def write_page(
        self,
        page_number: int,
        page: Page,
    ) -> None:
        data = page.to_bytes()

        try:
            Page.from_bytes(data)

        except PageError as error:
            raise PagerError(f"Cannot write invalid page: {error}") from error

        try:
            with self._path.open("r+b") as file:
                page_count = self._validate_file(file)

                self._validate_page_number(
                    page_number,
                    page_count,
                )

                offset = self._page_offset(page_number)

                file.seek(offset)

                written = file.write(data)

                if written != PAGE_SIZE:
                    raise PagerError(
                        f"Incomplete page write: {written} of {PAGE_SIZE} bytes"
                    )

        except OSError as error:
            raise PagerError(f"Cannot write page: {page_number}") from error
