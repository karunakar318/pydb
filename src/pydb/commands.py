from dataclasses import dataclass


@dataclass
class InsertCommand:
    user_id: int
    username: str


@dataclass
class SelectCommand:
    pass
