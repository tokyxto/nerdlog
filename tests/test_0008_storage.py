"""Checks for ticket 0008 (JSON storage). Written by the mentor; don't edit."""

import json
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from backlog.collection import Backlog
from backlog.errors import BacklogError, StorageError
from backlog.models import Entry, MediaKind, Status, Title
from backlog.storage import load, save

T0 = datetime(2026, 1, 1, 12, 30, tzinfo=UTC)


@pytest.fixture
def backlog() -> Backlog:
    result = Backlog()
    result.add(
        Entry(
            Title("Тіні забутих предків", MediaKind.MOVIE, 1, ("Drama", "Romance")),
            status=Status.COMPLETED,
            progress=1,
            score=10,
            added_at=T0,
            started_at=T0,
            finished_at=T0 + timedelta(days=3),
        )
    )
    result.add(Entry(Title("The Simpsons", MediaKind.SERIES), added_at=T0))
    return result


def test_round_trip(backlog: Backlog, tmp_path: Path) -> None:
    path = tmp_path / "backlog.json"
    save(backlog, path)
    assert list(load(path)) == list(backlog)


def test_round_trip_restores_real_types(backlog: Backlog, tmp_path: Path) -> None:
    path = tmp_path / "backlog.json"
    save(backlog, path)
    entry = next(iter(load(path)))
    assert isinstance(entry.status, Status)
    assert isinstance(entry.title.kind, MediaKind)
    assert isinstance(entry.title.genres, tuple)
    assert entry.added_at.tzinfo is not None


def test_dates_are_stored_in_utc(tmp_path: Path) -> None:
    backlog = Backlog()
    kyiv = timezone(timedelta(hours=2))
    local = datetime(2026, 1, 1, 14, 30, tzinfo=kyiv)
    backlog.add(Entry(Title("X", MediaKind.GAME), added_at=local))
    path = tmp_path / "backlog.json"
    save(backlog, path)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["entries"][0]["added_at"] == "2026-01-01T12:30:00+00:00"


def test_file_format(backlog: Backlog, tmp_path: Path) -> None:
    path = tmp_path / "backlog.json"
    save(backlog, path)
    text = path.read_text(encoding="utf-8")
    assert "Тіні забутих предків" in text, "store readable text, not \\u escapes"
    data = json.loads(text)
    assert data["version"] == 1
    assert data["entries"][1] == {
        "name": "The Simpsons",
        "kind": "series",
        "total_units": None,
        "genres": [],
        "status": "planned",
        "progress": 0,
        "score": None,
        "added_at": "2026-01-01T12:30:00+00:00",
        "started_at": None,
        "finished_at": None,
    }


def test_missing_file_is_an_empty_backlog(tmp_path: Path) -> None:
    assert len(load(tmp_path / "nope.json")) == 0


def test_save_creates_missing_folders(backlog: Backlog, tmp_path: Path) -> None:
    path = tmp_path / "a" / "b" / "backlog.json"
    save(backlog, path)
    assert path.is_file()


def test_save_leaves_no_temporary_files(backlog: Backlog, tmp_path: Path) -> None:
    path = tmp_path / "backlog.json"
    save(backlog, path)
    save(backlog, path)
    assert [p.name for p in tmp_path.iterdir()] == ["backlog.json"]


def test_failed_save_keeps_the_old_file(
    backlog: Backlog, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "backlog.json"
    save(backlog, path)
    before = path.read_text(encoding="utf-8")

    def broken_write(self: Path, *args: object, **kwargs: object) -> int:
        with self.open("w", encoding="utf-8") as f:
            f.write("{ half a fi")
        raise OSError("disk full")

    monkeypatch.setattr(Path, "write_text", broken_write)
    backlog.remove("The Simpsons")
    with pytest.raises(StorageError):
        save(backlog, path)
    assert path.read_text(encoding="utf-8") == before


ENTRY = {
    "name": "X",
    "kind": "series",
    "total_units": 12,
    "genres": [],
    "status": "planned",
    "progress": 0,
    "score": None,
    "added_at": "2026-01-01T12:30:00+00:00",
    "started_at": None,
    "finished_at": None,
}


def without(key: str) -> dict[str, object]:
    return {k: v for k, v in ENTRY.items() if k != key}


@pytest.mark.parametrize(
    "text",
    [
        "not json",
        "",
        "[]",
        "{}",
        '{"version": 2, "entries": []}',
        '{"version": 1}',
        '{"version": 1, "entries": [42]}',
        json.dumps({"version": 1, "entries": [without("name")]}),
        json.dumps({"version": 1, "entries": [ENTRY | {"kind": "podcast"}]}),
        json.dumps({"version": 1, "entries": [ENTRY | {"kind": "movie"}]}),
        json.dumps({"version": 1, "entries": [ENTRY | {"progress": 99}]}),
        json.dumps({"version": 1, "entries": [ENTRY | {"added_at": "yesterday"}]}),
        json.dumps({"version": 1, "entries": [ENTRY, ENTRY]}),
    ],
)
def test_bad_files_raise_storage_error_with_a_cause(text: str, tmp_path: Path) -> None:
    path = tmp_path / "backlog.json"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(StorageError, match="backlog.json"):
        load(path)


def test_original_error_is_kept_as_the_cause(tmp_path: Path) -> None:
    path = tmp_path / "backlog.json"
    path.write_text("not json", encoding="utf-8")
    with pytest.raises(StorageError) as info:
        load(path)
    assert isinstance(info.value.__cause__, json.JSONDecodeError)


def test_storage_error_is_a_backlog_error() -> None:
    assert issubclass(StorageError, BacklogError)
