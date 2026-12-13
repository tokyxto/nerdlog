import json
from datetime import UTC, datetime
from pathlib import Path

from backlog.collection import Backlog  # pyright: ignore[reportImplicitRelativeImport]
from backlog.errors import BacklogError, StorageError  # pyright: ignore[reportImplicitRelativeImport]
from backlog.models import Entry, MediaKind, Status, Title  # pyright: ignore[reportImplicitRelativeImport]


def _entries_to_dicts(
    backlog: Backlog,
) -> list[dict[str, tuple[str, ...] | int | str | None]]:
    entries = []
    for e in backlog:
        started_at = (
            e.started_at
            if e.started_at is None
            else e.started_at.astimezone(UTC).isoformat()
        )
        finished_at = (
            e.finished_at
            if e.finished_at is None
            else e.finished_at.astimezone(UTC).isoformat()
        )
        entry_dict = {
            "name": e.title.name,
            "kind": e.title.kind,
            "total_units": e.title.total_units,
            "genres": e.title.genres,
            "status": e.status,
            "progress": e.progress,
            "score": e.score,
            "added_at": e.added_at.astimezone(UTC).isoformat(),
            "started_at": started_at,
            "finished_at": finished_at,
        }
        entries.append(entry_dict)
    return entries


def save(backlog: Backlog, path: Path) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as err:
        raise StorageError(f"Failed to create a dir {path.parent}") from err
    entries = _entries_to_dicts(backlog)
    data: str = json.dumps({"version": 1, "entries": entries}, ensure_ascii=False)
    tmp: Path = path.with_name(path.name + ".tmp")
    try:
        tmp.write_text(data, encoding="utf-8")
        tmp.replace(path)
    except OSError as err:
        raise StorageError(f"Failed to create a file {path}") from err


def _dicts_to_backlog(raw_entries: list[object]) -> Backlog:
    backlog = Backlog()
    for ent in raw_entries:
        if not isinstance(ent, dict):
            raise ValueError("Every item in Entries must be a dict")
        title = Title(
            name=ent["name"],
            kind=MediaKind(ent["kind"]),
            total_units=ent["total_units"],
            genres=tuple(ent["genres"]),
        )
        entry = Entry(
            title=title,
            status=Status(ent["status"]),
            progress=ent["progress"],
            score=ent["score"],
            added_at=datetime.fromisoformat(ent["added_at"]),
            started_at=(
                None
                if ent["started_at"] is None
                else datetime.fromisoformat(ent["started_at"])
            ),
            finished_at=(
                None
                if ent["finished_at"] is None
                else datetime.fromisoformat(ent["finished_at"])
            ),
        )
        backlog.add(entry)
    return backlog


def load(path: Path) -> Backlog:
    try:
        raw_text: str = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return Backlog()
    except OSError as e:
        raise StorageError(f"Failed to load a file {path}") from e
    try:
        data = json.loads(raw_text)
        if not isinstance(data, dict):
            raise ValueError("Items in json must be dict")
        if data.get("version") != 1 or isinstance(data.get("version"), bool):
            raise ValueError(f"Wrong format of version: {data.get('version')!r}")
        raw_entries = data.get("entries")
        if not isinstance(raw_entries, list):
            raise ValueError("Entries row must be a list")
        return _dicts_to_backlog(raw_entries)
    except (ValueError, KeyError, TypeError, BacklogError) as e:
        raise StorageError(f"Failed to load a file {path}") from e
