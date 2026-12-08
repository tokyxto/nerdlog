"""Checks for ticket 0006 (Backlog collection). Written by the mentor; don't edit."""

import pytest

from backlog.collection import Backlog
from backlog.errors import (
    AmbiguousEntryError,
    BacklogError,
    DuplicateEntryError,
    EntryNotFoundError,
)
from backlog.models import Entry, MediaKind, Status, Title


def entry(
    name: str, kind: MediaKind = MediaKind.SERIES, status: Status = Status.PLANNED
) -> Entry:
    return Entry(Title(name, kind), status=status)


@pytest.fixture
def backlog() -> Backlog:
    result = Backlog()
    result.add(entry("Dark", status=Status.IN_PROGRESS))
    result.add(entry("Fargo", MediaKind.MOVIE, Status.IN_PROGRESS))
    result.add(entry("Fargo", MediaKind.SERIES))
    result.add(entry("Hades", MediaKind.GAME, Status.COMPLETED))
    return result


def names(entries: list[Entry]) -> list[str]:
    return [e.title.name for e in entries]


def test_new_backlog_is_empty() -> None:
    assert len(Backlog()) == 0
    assert list(Backlog()) == []


def test_backlogs_do_not_share_entries(backlog: Backlog) -> None:
    assert len(backlog) == 4
    assert len(Backlog()) == 0


def test_iteration_keeps_insertion_order(backlog: Backlog) -> None:
    assert names(list(backlog)) == ["Dark", "Fargo", "Fargo", "Hades"]


@pytest.mark.parametrize("query", ["Dark", "dark", "DARK", "  dark "])
def test_find_ignores_case_and_outer_spaces(backlog: Backlog, query: str) -> None:
    assert backlog.find(query).title.name == "Dark"


@pytest.mark.parametrize("query", ["Dar", "far", "", "Dark 2"])
def test_find_needs_the_whole_name(backlog: Backlog, query: str) -> None:
    with pytest.raises(EntryNotFoundError):
        backlog.find(query)


def test_find_handles_non_english_case_rules() -> None:
    backlog = Backlog()
    backlog.add(entry("Straße"))
    assert backlog.find("STRASSE").title.name == "Straße"


def test_find_without_kind_can_be_ambiguous(backlog: Backlog) -> None:
    with pytest.raises(AmbiguousEntryError):
        backlog.find("fargo")


def test_find_with_kind(backlog: Backlog) -> None:
    found = backlog.find("fargo", MediaKind.SERIES)
    assert found.title.kind is MediaKind.SERIES
    with pytest.raises(EntryNotFoundError):
        backlog.find("fargo", MediaKind.GAME)


@pytest.mark.parametrize("name", ["dark", " DARK "])
def test_same_name_and_kind_is_a_duplicate(backlog: Backlog, name: str) -> None:
    with pytest.raises(DuplicateEntryError):
        backlog.add(entry(name))
    assert len(backlog) == 4


def test_remove_returns_the_entry(backlog: Backlog) -> None:
    removed = backlog.remove("fargo", MediaKind.MOVIE)
    assert removed.title.kind is MediaKind.MOVIE
    assert len(backlog) == 3
    assert backlog.find("fargo").title.kind is MediaKind.SERIES


def test_remove_missing_or_ambiguous(backlog: Backlog) -> None:
    with pytest.raises(EntryNotFoundError):
        backlog.remove("nope")
    with pytest.raises(AmbiguousEntryError):
        backlog.remove("Fargo")
    assert len(backlog) == 4


def test_filter_without_arguments_returns_everything(backlog: Backlog) -> None:
    assert len(backlog.filter()) == 4


def test_filter_by_status(backlog: Backlog) -> None:
    found = backlog.filter(status=Status.IN_PROGRESS)
    assert names(found) == ["Dark", "Fargo"]


def test_filter_by_kind(backlog: Backlog) -> None:
    assert names(backlog.filter(kind=MediaKind.GAME)) == ["Hades"]


def test_filter_combines_conditions(backlog: Backlog) -> None:
    found = backlog.filter(status=Status.IN_PROGRESS, kind=MediaKind.MOVIE)
    assert names(found) == ["Fargo"]
    assert backlog.filter(status=Status.DROPPED, kind=MediaKind.GAME) == []


def test_changing_the_filter_result_does_not_change_the_backlog(
    backlog: Backlog,
) -> None:
    backlog.filter().clear()
    assert len(backlog) == 4


@pytest.mark.parametrize(
    "error", [AmbiguousEntryError, DuplicateEntryError, EntryNotFoundError]
)
def test_errors_share_the_base_class(error: type[Exception]) -> None:
    assert issubclass(error, BacklogError)
