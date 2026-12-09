"""Checks for ticket 0007 (stats). Written by the mentor; don't edit."""

import pytest

from backlog.models import Entry, MediaKind, Status, Title
from backlog.stats import (
    Stats,
    average_score,
    completion_rate,
    count_by_status,
    summarize,
    top_genres,
)


def entry(
    status: Status = Status.PLANNED,
    score: int | None = None,
    genres: tuple[str, ...] = (),
) -> Entry:
    return Entry(
        Title("X", MediaKind.SERIES, genres=genres), status=status, score=score
    )


def test_counts_include_zeros() -> None:
    assert count_by_status([]) == dict.fromkeys(Status, 0)
    counts = count_by_status([entry(), entry(), entry(Status.DROPPED)])
    assert counts[Status.PLANNED] == 2
    assert counts[Status.DROPPED] == 1
    assert counts[Status.COMPLETED] == 0
    assert set(counts) == set(Status)


def test_completion_rate_ignores_planned_entries() -> None:
    entries = [
        entry(Status.COMPLETED),
        entry(Status.DROPPED),
        entry(Status.PAUSED),
        entry(Status.IN_PROGRESS),
        entry(Status.PLANNED),
    ]
    assert completion_rate(entries) == pytest.approx(0.25)


def test_completion_rate_when_nothing_was_started() -> None:
    assert completion_rate([]) == 0.0
    assert completion_rate([entry(), entry()]) == 0.0


def test_average_score_skips_unrated() -> None:
    assert average_score([entry(score=8), entry(), entry(score=9)]) == 8.5


def test_average_score_without_ratings_is_none() -> None:
    assert average_score([]) is None
    assert average_score([entry()]) is None


def test_top_genres_are_counted_and_limited() -> None:
    entries = [
        entry(genres=("Drama", "Fantasy")),
        entry(genres=("Fantasy", "Action")),
        entry(genres=("Fantasy", "Drama")),
        entry(),
    ]
    assert top_genres(entries, 2) == [("Fantasy", 3), ("Drama", 2)]


def test_top_genres_ties_are_alphabetical() -> None:
    entries = [entry(genres=("Sports",)), entry(genres=("Comedy",))]
    assert top_genres(entries) == [("Comedy", 1), ("Sports", 1)]


def test_tie_order_is_applied_before_the_limit() -> None:
    entries = [entry(genres=("C", "B", "A"))]
    assert top_genres(entries, 2) == [("A", 1), ("B", 1)]


def test_top_genres_default_limit_is_three() -> None:
    assert len(top_genres([entry(genres=("A", "B", "C", "D"))])) == 3


def test_summarize_accepts_a_one_shot_generator() -> None:
    source = [entry(Status.COMPLETED, 9, ("Drama",)), entry(Status.DROPPED, 5)]
    stats = summarize(e for e in source)
    assert stats == Stats(
        total=2,
        by_status=count_by_status(source),
        completion_rate=0.5,
        average_score=7.0,
        top_genres=[("Drama", 1)],
    )
