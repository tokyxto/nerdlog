from dataclasses import dataclass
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


UNIT_NAMES: dict[MediaKind, str | None] = {
    MediaKind.SERIES: "episodes",
    MediaKind.GAME: "hours",
    MediaKind.MOVIE: None,
}


@dataclass(frozen=True)
class Title:
    name: str
    kind: MediaKind
    total_units: int | None = None
    genres: tuple[str, ...] = ()

    @property
    def unit_name(self) -> str | None:
        return UNIT_NAMES[self.kind]

    @override
    def __str__(self) -> str:
        if self.unit_name is None:
            return f"{self.name} ({self.kind})"
        number: int | str = "?" if self.total_units is None else self.total_units
        return f"{self.name} ({self.kind}, {number} {self.unit_name})"
