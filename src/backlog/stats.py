from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass

from backlog.models import Entry, Status  # pyright: ignore[reportImplicitRelativeImport]


@dataclass(frozen=True)
class Stats:
    total: int
    by_status: dict[Status, int]
    completion_rate: float
    average_score: float | None
    top_genres: list[tuple[str, int]]


def count_by_status(backlog: Iterable[Entry]) -> dict[Status, int]:
    st_dict: dict[Status, int] = dict.fromkeys(Status, 0)
    for e in backlog:
        st_dict[e.status] += 1
    return st_dict


def completion_rate(backlog: Iterable[Entry]) -> float:
    completed = 0
    total = 0
    for status, cnt in count_by_status(backlog).items():
        if status is Status.COMPLETED:
            completed += cnt
        if status is not Status.PLANNED:
            total += cnt
    if total == 0:
        return 0.0
    return completed / total


def average_score(backlog: Iterable[Entry]) -> float | None:
    scores = 0
    count = 0
    for e in backlog:
        if e.score is not None:
            scores += e.score
            count += 1
    if count == 0:
        return None
    return scores / count


def top_genres(backlog: Iterable[Entry], n: int = 3) -> list[tuple[str, int]]:
    genres_cnt: Counter[str] = Counter[str]()
    for e in backlog:
        for genre in e.title.genres:
            genres_cnt[genre] += 1
    c: list[tuple[str, int]] = sorted(genres_cnt.items(), key=lambda x: (-x[1], x[0]))[
        :n
    ]
    return c


def summarize(backlog: Iterable[Entry]) -> Stats:
    entries: list[Entry] = list[Entry](backlog)
    return Stats(
        len(entries),
        by_status=count_by_status(entries),
        completion_rate=completion_rate(entries),
        average_score=average_score(entries),
        top_genres=top_genres(entries),
    )
