import pytest

from pydb.commands import InsertCommand, SelectCommand
from pydb.errors import ParseError
from pydb.parser import parse_command


def test_parse_insert():
    result = parse_command("insert 1 karun")

    assert result == InsertCommand(1, "karun")


def test_parse_select():
    result = parse_command("select")

    assert result == SelectCommand()


def test_parse_uppercase_command():
    result = parse_command("INSERT 1 Karun")

    assert result == InsertCommand(1, "Karun")


def test_parse_extra_whitespace():
    result = parse_command("  insert   1   karun  ")

    assert result == InsertCommand(1, "karun")


def test_parse_empty_command():
    assert parse_command("") is None


def test_parse_whitespace_command():
    assert parse_command("   ") is None


def test_parse_missing_arguments():
    with pytest.raises(ParseError):
        parse_command("insert 1")


def test_parse_extra_arguments():
    with pytest.raises(ParseError):
        parse_command("insert 1 karun extra")


def test_parse_invalid_id():
    with pytest.raises(ParseError):
        parse_command("insert abc karun")


def test_parse_negative_id():
    with pytest.raises(ParseError):
        parse_command("insert -1 karun")


def test_parse_invalid_select():
    with pytest.raises(ParseError):
        parse_command("select extra")


def test_parse_unknown_command():
    with pytest.raises(ParseError):
        parse_command("hello")


def test_parse_zero_id():
    assert parse_command("insert 0 karun") == InsertCommand(0, "karun")
