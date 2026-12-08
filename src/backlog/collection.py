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

    @staticmethod
    def _normalize(name: str) -> str:
        return name.strip().casefold()

    def _matches(self, name: str, kind: MediaKind | None = None) -> list[Entry]:
        target: str = self._normalize(name)
        return [
            e
            for e in self._entries
            if self._normalize(e.title.name) == target
            and (kind is None or e.title.kind is kind)
        ]

    def add(self, entry: Entry) -> None:
        if self._matches(entry.title.name, entry.title.kind):
                raise DuplicateEntryError(entry.title.name, entry.title.kind)
        self._entries.append(entry)

    def find(self, name: str, kind: MediaKind | None = None) -> Entry:
        matches = self._matches(name, kind)
        if not matches:
            raise EntryNotFoundError(name)
        if len(matches) > 1:
            raise AmbiguousEntryError(name, len(matches))
        return matches[0]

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
