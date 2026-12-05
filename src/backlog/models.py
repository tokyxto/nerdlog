from dataclasses import dataclass, field, fields
from datetime import UTC, datetime
from enum import StrEnum
from typing import override

from backlog.errors import InvalidTransitionError, ValidationError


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


ALLOWED_TRANSITION: dict[Status, set[Status]] = {
    Status.PLANNED: {Status.IN_PROGRESS, Status.DROPPED},
    Status.IN_PROGRESS: {Status.COMPLETED, Status.PAUSED, Status.DROPPED},
    Status.PAUSED: {Status.IN_PROGRESS, Status.DROPPED},
    Status.DROPPED: {Status.PLANNED, Status.IN_PROGRESS},
    Status.COMPLETED: {Status.IN_PROGRESS},
}

UNIT_NAMES: dict[MediaKind, str | None] = {
    MediaKind.SERIES: "episodes",
    MediaKind.GAME: "hours",
    MediaKind.MOVIE: None,
}

SCORES: list[int | None] = [*range(1, 11), None]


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

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValidationError(f"title name must not be blank, got {self.name!r}")
        if self.total_units is not None and self.total_units < 1:
            raise ValidationError(
                f"total units need to be None or at least 1, got {self.total_units}"
            )
        if self.kind is MediaKind.MOVIE and self.total_units is None:
            object.__setattr__(self, "total_units", 1)
        if self.kind is MediaKind.MOVIE and self.total_units != 1:
            raise ValidationError(
                f"total units for movie should be None or 1, got {self.total_units}"
            )


@dataclass
class Entry:
    title: Title
    status: Status = Status.PLANNED
    progress: int = 0
    score: int | None = None
    added_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    started_at: datetime | None = None
    finished_at: datetime | None = None

    def __post_init__(self) -> None:
        for fld in fields(self):
            value = getattr(self, fld.name)
            if isinstance(value, datetime) and value.utcoffset() is None:
                raise ValidationError(f"{fld.name} should be aware, not naive: {value}")
        if self.finished_at and self.started_at:
            if self.finished_at < self.started_at:
                finish: datetime = self.finished_at
                start: datetime = self.started_at
                raise ValidationError(
                    f"finished date cant be before started date, got {finish} < {start}"
                )
        self._check_progress(value=self.progress)
        self._check_score(value=self.score)

    def _check_progress(self, value: int) -> None:
        if value < 0:
            raise ValidationError(f"progress cant be negative, got {value}")
        if self.title.total_units is not None:
            if value > self.title.total_units:
                tt_units: int = self.title.total_units
                raise ValidationError(
                    f"progress cant be more than total units, {value} > {tt_units}"
                )

    def _check_score(self, value: int | None) -> None:
        if type(value) is int or value is None:
            if value not in SCORES:
                raise ValidationError(
                    f"score should be in range 1 to 10 inclusive, got {value}"
                )
        else:
            raise ValidationError(f"score should be an integer number, got {value}")

    def rate(self, score: int | None) -> None:
        self._check_score(score)
        self.score = score

    def set_status(self, new: Status, *, now: datetime | None = None) -> None:
        total: int | None = self.title.total_units
        if now is None:
            now = datetime.now(UTC)
        if new is self.status:
            return
        if new not in ALLOWED_TRANSITION[self.status]:
            raise InvalidTransitionError(self.status, new)
        if new is Status.IN_PROGRESS:
            if self.status is Status.COMPLETED:
                self.progress = 0
                self.started_at = None
                self.finished_at = None
            if self.started_at is None:
                self.started_at = now
        if new is Status.COMPLETED:
            if total is not None:
                self.progress = total
            self.finished_at = now
        self.status = new

    def set_progress(self, value: int, *, now: datetime | None = None) -> None:
        self._check_progress(value)
        total: int | None = self.title.total_units
        if now is None:
            now = datetime.now(UTC)
        if self.status is Status.PLANNED or self.status is Status.IN_PROGRESS:
            if value > 0:
                self.set_status(Status.IN_PROGRESS, now=now)
                if value == total:
                    self.set_status(Status.COMPLETED, now=now)
            self.progress = value
        else:
            raise InvalidTransitionError(current=self.status, new=Status.IN_PROGRESS)
