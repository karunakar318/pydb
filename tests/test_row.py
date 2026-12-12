from dataclasses import FrozenInstanceError

import pytest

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
