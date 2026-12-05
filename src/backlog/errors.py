class BacklogError(Exception):
    """Base of all errors in Backlog app."""


class ValidationError(BacklogError):
    pass


class InvalidTransitionError(BacklogError):
    def __init__(self, current: object, new: object) -> None:
        super().__init__(f"cannot change a title status from {current} to {new}")
        self.current: object = current
        self.new: object = new
