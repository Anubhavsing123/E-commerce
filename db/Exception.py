class DatabaseError(Exception):
    """Base exception for database errors."""
    pass


class DatabaseConnectionError(DatabaseError):
    """Raised when database connection fails."""
    pass


class DatabaseQueryError(DatabaseError):
    """Raised when a database query fails."""
    pass


class DatabaseTransactionError(DatabaseError):
    """Raised when a database transaction fails."""
    pass


class DatabaseRecordNotFoundError(DatabaseError):
    """Raised when a requested database record does not exist."""
    pass