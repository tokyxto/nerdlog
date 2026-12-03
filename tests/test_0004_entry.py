"""Checks for ticket 0004 (Entry and validation). Written by the mentor; don't edit."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from backlog.errors import BacklogError, ValidationError
from backlog.models import Entry, MediaKind, Status, Title

DARK = Title("Dark", MediaKind.SERIES, 26)
OPEN_ENDED = Title("The Simpsons", MediaKind.SERIES)
T0 = datetime(2026, 1, 1, tzinfo=UTC)


def test_error_hierarchy() -> None:
    assert issubclass(ValidationError, BacklogError)
    assert issubclass(BacklogError, Exception)
    assert not issubclass(BacklogError, ValueError)


@pytest.mark.parametrize("name", ["", "   ", "\t\n"])
def test_blank_title_name_is_rejected(name: str) -> None:
    with pytest.raises(ValidationError):
        Title(name, MediaKind.SERIES)


@pytest.mark.parametrize("total", [0, -1])
def test_total_must_be_positive(total: int) -> None:
    with pytest.raises(ValidationError):
        Title("X", MediaKind.SERIES, total)


def test_movie_total_is_always_one() -> None:
    arrival = Title("Arrival", MediaKind.MOVIE)
    assert arrival.total_units == 1
    assert arrival == Title("Arrival", MediaKind.MOVIE, 1)


@pytest.mark.parametrize("total", [0, 2])
def test_movie_with_another_total_is_rejected(total: int) -> None:
    with pytest.raises(ValidationError):
        Title("Arrival", MediaKind.MOVIE, total)


@pytest.mark.parametrize("kind", [MediaKind.SERIES, MediaKind.GAME])
def test_other_kinds_may_have_an_unknown_total(kind: MediaKind) -> None:
    assert Title("X", kind).total_units is None


def test_movie_progress_is_zero_or_one() -> None:
    arrival = Title("Arrival", MediaKind.MOVIE)
    assert Entry(arrival, progress=1).progress == 1
    with pytest.raises(ValidationError):
        Entry(arrival, progress=2)


def test_entry_defaults() -> None:
    before = datetime.now(UTC)
    entry = Entry(DARK)
    assert entry.status is Status.PLANNED
    assert entry.progress == 0
    assert entry.score is None
    assert entry.started_at is None
    assert entry.finished_at is None
    assert before <= entry.added_at <= datetime.now(UTC)


def test_given_added_at_is_kept() -> None:
    assert Entry(DARK, added_at=T0).added_at == T0


def test_added_at_is_computed_for_each_entry() -> None:
    first = Entry(DARK)
    second = Entry(DARK)
    assert first.added_at is not second.added_at


@pytest.mark.parametrize("progress", [0, 1, 26])
def test_valid_progress(progress: int) -> None:
    assert Entry(DARK, progress=progress).progress == progress


@pytest.mark.parametrize("progress", [-1, 27])
def test_invalid_progress(progress: int) -> None:
    with pytest.raises(ValidationError):
        Entry(DARK, progress=progress)


def test_progress_has_no_upper_limit_when_total_is_unknown() -> None:
    assert Entry(OPEN_ENDED, progress=800).progress == 800


def test_negative_progress_is_rejected_when_total_is_unknown() -> None:
    with pytest.raises(ValidationError):
        Entry(OPEN_ENDED, progress=-1)


@pytest.mark.parametrize("score", [1, 10])
def test_valid_score(score: int) -> None:
    assert Entry(DARK, score=score).score == score


@pytest.mark.parametrize("score", [0, 11, -3])
def test_invalid_score(score: int) -> None:
    with pytest.raises(ValidationError):
        Entry(DARK, score=score)


@pytest.mark.parametrize("field", ["added_at", "started_at", "finished_at"])
def test_naive_datetimes_are_rejected(field: str) -> None:
    with pytest.raises(ValidationError, match=field):
        Entry(DARK, **{field: datetime(2026, 1, 1)})  # type: ignore[arg-type]


def test_any_timezone_is_accepted() -> None:
    kyiv = timezone(timedelta(hours=2))
    assert Entry(DARK, added_at=datetime(2026, 1, 1, tzinfo=kyiv))


def test_cannot_finish_before_starting() -> None:
    with pytest.raises(ValidationError):
        Entry(DARK, started_at=T0, finished_at=T0 - timedelta(seconds=1))


def test_mixing_naive_and_aware_dates_is_a_validation_error() -> None:
    with pytest.raises(ValidationError, match="started_at"):
        Entry(DARK, started_at=datetime(2026, 1, 1), finished_at=T0)


def test_can_start_and_finish_at_the_same_moment() -> None:
    assert Entry(DARK, started_at=T0, finished_at=T0).finished_at == T0


def test_error_message_shows_the_bad_value() -> None:
    with pytest.raises(ValidationError, match="27"):
        Entry(DARK, progress=27)
