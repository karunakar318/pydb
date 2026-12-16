from dataclasses import FrozenInstanceError

import pytest

from pydb.errors import ValidationError
from pydb.row import Row


def test_row_creation():
    row = Row(1, "karun")

    assert row.user_id == 1
    assert row.username == "karun"


def test_row_equality():
    row1 = Row(1, "karun")
    row2 = Row(1, "karun")

    assert row1 == row2
    assert row1 is not row2


def test_row_is_immutable():
    row = Row(1, "karun")

    with pytest.raises(FrozenInstanceError):
        row.username = "john"


def test_row_rejects_negative_id():
    with pytest.raises(ValidationError, match="ID cannot be negative"):
        Row(-1, "karun")


@pytest.mark.parametrize("invalid_id", ["abc", 1.5, True, None])
def test_row_rejects_invalid_id_type(invalid_id):
    with pytest.raises(ValidationError, match="ID must be an integer"):
        Row(invalid_id, "karun")


@pytest.mark.parametrize("invalid_username", [123, None, True])
def test_row_rejects_invalid_username_type(invalid_username):
    with pytest.raises(ValidationError, match="Username must be a string"):
        Row(1, invalid_username)


@pytest.mark.parametrize("username", ["", "   ", "\t"])
def test_row_rejects_empty_username(username):
    with pytest.raises(ValidationError, match="Username cannot be empty"):
        Row(1, username)


def test_row_accepts_zero_id():
    assert Row(0, "karun").user_id == 0


def test_row_accepts_numeric_username():
    assert Row(1, "123").username == "123"
