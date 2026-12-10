"""Domain exceptions."""


class AppError(Exception):
    """Base class for expected, Subclasses MUST declare ``status_code``.

    There is deliberately no default.
    """

    status_code: int

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "status_code" not in cls.__dict__:
            raise TypeError(f"{cls.__name__} must define status_code")


class DuplicateError(AppError):
    """A live record with these values already exists."""

    status_code = 400


class UnknownNodeError(AppError):
    """Request named a node that does not exist, or has been deleted."""

    status_code = 400


class NotFoundError(AppError):
    """Requested resource does not exist."""

    status_code = 404
