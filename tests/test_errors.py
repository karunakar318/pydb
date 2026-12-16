import pytest

from pydb.errors import (
    DatabaseError,
    DuplicateIDError,
    ParseError,
    ValidationError,
)


@pytest.mark.parametrize(
    "error_class",
    [ParseError, DuplicateIDError, ValidationError],
)
def test_database_error_inheritance(error_class):
    assert issubclass(error_class, DatabaseError)


@pytest.mark.parametrize(
    "error_class",
    [ParseError, DuplicateIDError, ValidationError],
)
def test_database_error_catches_subclasses(error_class):
    with pytest.raises(DatabaseError):
        raise error_class("Test error")
