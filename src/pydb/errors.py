class DatabaseError(Exception):
    pass


class ParseError(DatabaseError):
    pass


class DuplicateIDError(DatabaseError):
    pass


class ValidationError(DatabaseError):
    pass


class SerializationError(DatabaseError):
    pass


class DeserializationError(DatabaseError):
    pass


class StorageError(DatabaseError):
    pass


class FileHeaderError(DatabaseError):
    pass


class PageError(DatabaseError):
    pass


class PagerError(DatabaseError):
    pass


class CursorError(DatabaseError):
    pass
