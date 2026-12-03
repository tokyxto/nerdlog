class BacklogError(Exception):
    """Base of all errors in Backlog app."""


class ValidationError(BacklogError):
    pass
