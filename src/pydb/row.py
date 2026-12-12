from dataclasses import dataclass


@dataclass(frozen=True)
class Row:
    user_id: int
    username: str
