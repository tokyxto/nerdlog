"""Checks for ticket 0005 (progress rules). Written by the mentor; don't edit."""

from copy import copy
from datetime import UTC, datetime, timedelta

import pytest

from backlog.errors import BacklogError, InvalidTransitionError, ValidationError
from backlog.models import Entry, MediaKind, Status, Title

DARK = Title("Dark", MediaKind.SERIES, 26)
OPEN_ENDED = Title("The Simpsons", MediaKind.SERIES)
T0 = datetime(2026, 1, 1, tzinfo=UTC)
T1 = T0 + timedelta(days=1)

ALLOWED = {
    (Status.PLANNED, Status.IN_PROGRESS),
    (Status.PLANNED, Status.DROPPED),
    (Status.IN_PROGRESS, Status.COMPLETED),
    (Status.IN_PROGRESS, Status.PAUSED),
    (Status.IN_PROGRESS, Status.DROPPED),
    (Status.PAUSED, Status.IN_PROGRESS),
    (Status.PAUSED, Status.DROPPED),
    (Status.DROPPED, Status.PLANNED),
    (Status.DROPPED, Status.IN_PROGRESS),
    (Status.COMPLETED, Status.IN_PROGRESS),
}


def make(status: Status = Status.PLANNED, progress: int = 0) -> Entry:
    return Entry(DARK, status=status, progress=progress, added_at=T0)


@pytest.mark.parametrize("current", list(Status))
@pytest.mark.parametrize("new", list(Status))
def test_transition_table(current: Status, new: Status) -> None:
    entry = make(current)
    if current is new or (current, new) in ALLOWED:
        entry.set_status(new, now=T1)
        assert entry.status is new
    else:
        with pytest.raises(InvalidTransitionError) as info:
            entry.set_status(new, now=T1)
        assert info.value.current is current
        assert info.value.new is new
        assert entry.status is current


def test_invalid_transition_is_a_backlog_error() -> None:
    assert issubclass(InvalidTransitionError, BacklogError)


def test_setting_the_same_status_changes_nothing() -> None:
    entry = make(Status.COMPLETED, 26)
    before = copy(entry)
    entry.set_status(Status.COMPLETED, now=T1)
    assert entry == before


def test_first_progress_starts_the_entry() -> None:
    entry = make()
    entry.set_progress(1, now=T1)
    assert (entry.status, entry.progress) == (Status.IN_PROGRESS, 1)
    assert entry.started_at == T1


def test_zero_progress_does_not_start_a_planned_entry() -> None:
    entry = make()
    entry.set_progress(0, now=T1)
    assert entry.status is Status.PLANNED
    assert entry.started_at is None


def test_started_at_is_set_only_once() -> None:
    entry = make()
    entry.set_progress(1, now=T0)
    entry.set_progress(2, now=T1)
    assert entry.started_at == T0


def test_reaching_the_total_completes_the_entry() -> None:
    entry = make(Status.IN_PROGRESS, 25)
    entry.set_progress(26, now=T1)
    assert entry.status is Status.COMPLETED
    assert entry.finished_at == T1


def test_planned_entry_can_be_finished_in_one_step() -> None:
    entry = make()
    entry.set_progress(26, now=T1)
    assert entry.status is Status.COMPLETED
    assert entry.started_at == entry.finished_at == T1


def test_watching_a_movie_completes_it() -> None:
    entry = Entry(Title("Arrival", MediaKind.MOVIE), added_at=T0)
    entry.set_progress(1, now=T1)
    assert (entry.status, entry.progress) == (Status.COMPLETED, 1)
    assert entry.started_at == entry.finished_at == T1


def test_unknown_total_never_auto_completes() -> None:
    entry = Entry(OPEN_ENDED, added_at=T0)
    entry.set_progress(800, now=T1)
    assert entry.status is Status.IN_PROGRESS


@pytest.mark.parametrize("progress", [-1, 27])
def test_bad_progress_leaves_the_entry_unchanged(progress: int) -> None:
    entry = make()
    before = copy(entry)
    with pytest.raises(ValidationError):
        entry.set_progress(progress, now=T1)
    assert entry == before


@pytest.mark.parametrize("status", [Status.PAUSED, Status.DROPPED, Status.COMPLETED])
def test_progress_needs_an_active_entry(status: Status) -> None:
    entry = make(status, 5)
    before = copy(entry)
    with pytest.raises(InvalidTransitionError):
        entry.set_progress(6, now=T1)
    assert entry == before


def test_progress_may_be_corrected_downwards() -> None:
    entry = make(Status.IN_PROGRESS, 12)
    entry.set_progress(10, now=T1)
    assert entry.progress == 10


def test_progress_may_be_corrected_to_zero() -> None:
    entry = make(Status.IN_PROGRESS, 12)
    entry.set_progress(0, now=T1)
    assert (entry.status, entry.progress) == (Status.IN_PROGRESS, 0)


def test_marking_completed_fills_in_the_progress() -> None:
    entry = make(Status.IN_PROGRESS, 3)
    entry.set_status(Status.COMPLETED, now=T1)
    assert entry.progress == 26
    assert entry.finished_at == T1


def test_marking_open_ended_title_completed_keeps_progress() -> None:
    entry = Entry(OPEN_ENDED, status=Status.IN_PROGRESS, progress=7, added_at=T0)
    entry.set_status(Status.COMPLETED, now=T1)
    assert entry.progress == 7


def test_marking_open_ended_title_completed_sets_finished_at() -> None:
    entry = Entry(OPEN_ENDED, status=Status.IN_PROGRESS, progress=7, added_at=T0)
    entry.set_status(Status.COMPLETED, now=T1)
    assert (entry.status, entry.finished_at) == (Status.COMPLETED, T1)


def test_reopening_a_completed_entry_restarts_it() -> None:
    entry = make()
    entry.set_progress(26, now=T0)
    entry.set_status(Status.IN_PROGRESS, now=T1)
    assert entry.progress == 0
    assert entry.started_at == T1
    assert entry.finished_at is None


def test_resuming_a_paused_entry_keeps_progress_and_start() -> None:
    entry = make()
    entry.set_progress(5, now=T0)
    entry.set_status(Status.PAUSED, now=T0)
    entry.set_status(Status.IN_PROGRESS, now=T1)
    assert (entry.progress, entry.started_at) == (5, T0)


def test_now_defaults_to_current_utc_time() -> None:
    entry = make()
    before = datetime.now(UTC)
    entry.set_progress(1)
    assert entry.started_at is not None
    assert before <= entry.started_at <= datetime.now(UTC)


def test_set_status_now_defaults_to_current_utc_time() -> None:
    entry = make(Status.IN_PROGRESS, 3)
    before = datetime.now(UTC)
    entry.set_status(Status.COMPLETED)
    assert entry.finished_at is not None
    assert before <= entry.finished_at <= datetime.now(UTC)


def test_rate_and_clear_score() -> None:
    entry = make()
    entry.rate(9)
    assert entry.score == 9
    entry.rate(None)
    assert entry.score is None


@pytest.mark.parametrize("score", [0, 11])
def test_bad_score_keeps_the_old_one(score: int) -> None:
    entry = make()
    entry.rate(8)
    with pytest.raises(ValidationError):
        entry.rate(score)
    assert entry.score == 8
