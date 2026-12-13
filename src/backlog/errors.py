class BacklogError(Exception):
    """Base of all errors in Backlog app."""


class ValidationError(BacklogError):
    pass


class InvalidTransitionError(BacklogError):
    def __init__(self, current: object, new: object) -> None:
        super().__init__(f"cannot change a title status from {current} to {new}")
        self.current: object = current
        self.new: object = new


class EntryNotFoundError(BacklogError):
    def __init__(self, name: str) -> None:
        super().__init__(f"entry '{name}' not found")
        self.name: str = name


class DuplicateEntryError(BacklogError):
    def __init__(self, name: str, kind: str) -> None:
        super().__init__(f"{name} ({kind}) entry already exists")
        self.name: str = name
        self.kind: str = kind


class AmbiguousEntryError(BacklogError):
    def __init__(self, name: str, num: int) -> None:
        super().__init__(f"found {num} entries of {name}, specify kind")
        self.name: str = name


class StorageError(BacklogError):
    pass
