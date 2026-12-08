from collections.abc import Iterator

from backlog.errors import AmbiguousEntryError, DuplicateEntryError, EntryNotFoundError  # pyright: ignore[reportImplicitRelativeImport]
from backlog.models import Entry, MediaKind, Status  # pyright: ignore[reportImplicitRelativeImport]


class Backlog:
    def __init__(self) -> None:
        self._entries: list[Entry] = []

    def __len__(self) -> int:
        return len(self._entries)

    def __iter__(self) -> Iterator[Entry]:
        return iter(self._entries)

    def _normalize(self, name: str) -> str:
        return name.strip().casefold()

    def add(self, entry: Entry) -> None:
        name: str = self._normalize(entry.title.name)
        kind: MediaKind = entry.title.kind
        for e in self._entries:
            if name == self._normalize(e.title.name) and kind is e.title.kind:
                raise DuplicateEntryError(e.title.name, kind)
        self._entries.append(entry)

    def find(self, name: str, kind: MediaKind | None = None) -> Entry:
        title: str = self._normalize(name)
        findings: list[Entry] = []
        for e in self._entries:
            tt: str = self._normalize(e.title.name)
            if title == tt:
                if kind is None or kind is e.title.kind:
                    findings.append(e)
        if len(findings) > 1:
            raise AmbiguousEntryError(name, len(findings))
        if len(findings) < 1:
            raise EntryNotFoundError(name)
        return findings[0]

    def remove(self, name: str, kind: MediaKind | None = None) -> Entry:
        entry: Entry = self.find(name, kind)
        self._entries.remove(entry)
        return entry

    def filter(
        self, *, status: Status | None = None, kind: MediaKind | None = None
    ) -> list[Entry]:
        return [
            e
            for e in self._entries
            if (status is None or e.status is status)
            and (kind is None or e.title.kind is kind)
        ]
