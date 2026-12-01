"""Checks for ticket 0003 (enums and Title). Written by the mentor; don't edit."""

from dataclasses import FrozenInstanceError

import pytest

from backlog.models import MediaKind, Status, Title


def test_enum_values() -> None:
    assert [k.value for k in MediaKind] == ["movie", "series", "game"]
    assert [s.value for s in Status] == [
        "planned",
        "in_progress",
        "completed",
        "paused",
        "dropped",
    ]


def test_enum_members_behave_like_strings() -> None:
    assert f"{MediaKind.SERIES}" == "series"
    assert MediaKind("movie") is MediaKind.MOVIE


def test_unknown_enum_value_is_rejected() -> None:
    with pytest.raises(ValueError):
        MediaKind("podcast")


def test_title_defaults() -> None:
    title = Title("The Simpsons", MediaKind.SERIES)
    assert title.total_units is None
    assert title.genres == ()


def test_title_is_immutable() -> None:
    title = Title("Dark", MediaKind.SERIES, 26)
    with pytest.raises(FrozenInstanceError):
        title.name = "Other"  # type: ignore[misc]


def test_equal_titles_are_equal_and_hashable() -> None:
    a = Title("Dark", MediaKind.SERIES, 26, ("Fantasy",))
    b = Title("Dark", MediaKind.SERIES, 26, ("Fantasy",))
    assert a == b
    assert len({a, b}) == 1
    assert a != Title("Dark", MediaKind.GAME, 26, ("Fantasy",))


@pytest.mark.parametrize(
    ("kind", "unit"),
    [
        (MediaKind.SERIES, "episodes"),
        (MediaKind.GAME, "hours"),
        (MediaKind.MOVIE, None),
    ],
)
def test_unit_name(kind: MediaKind, unit: str | None) -> None:
    assert Title("X", kind).unit_name == unit


def test_str() -> None:
    assert str(Title("Dark", MediaKind.SERIES, 26)) == "Dark (series, 26 episodes)"
    simpsons = Title("The Simpsons", MediaKind.SERIES)
    assert str(simpsons) == "The Simpsons (series, ? episodes)"


def test_str_of_a_movie_has_no_units() -> None:
    assert str(Title("Arrival", MediaKind.MOVIE)) == "Arrival (movie)"
