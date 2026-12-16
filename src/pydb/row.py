from dataclasses import dataclass

from pydb.errors import ValidationError


@dataclass(frozen=True)
class Row:
    user_id: int
    username: str

    def __post_init__(self) -> None:
        if type(self.user_id) is not int:
            raise ValidationError("ID must be an integer")

        if self.user_id < 0:
            raise ValidationError("ID cannot be negative")

        if not isinstance(self.username, str):
            raise ValidationError("Username must be a string")

        if not self.username.strip():
            raise ValidationError("Username cannot be empty")
