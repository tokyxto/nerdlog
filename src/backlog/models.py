from dataclasses import dataclass, field
from enum import StrEnum
from typing import override


class MediaKind(StrEnum):
    MOVIE = "movie"
    SERIES = "series"
    GAME = "game"


class Status(StrEnum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    PAUSED = "paused"
    DROPPED = "dropped"


@dataclass(frozen=True)
class Title:
    name: str
    kind: str
    total_units: int | None = None
    genres: tuple[str, ...] = field(default_factory=tuple[str])

    @property
    def unit_name(self) -> str | None:
        if self.kind == "series":
            return "episodes"
        elif self.kind == "game":
            return "hours"
        return None

    @override
    def __str__(self) -> str:
        if self.unit_name is None:
            return f"{self.name} ({self.kind})"
        elif self.total_units is None:
            return f"{self.name} ({self.kind}, ? {self.unit_name})"
        return f"{self.name} ({self.kind}, {self.total_units} {self.unit_name})"
