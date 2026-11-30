# Backlog

A personal tracker for movies, TV series and video games, with a notifier for new
releases.

> **Status:** early development. The project skeleton and dev tooling are in
> place; the features below are planned.

## Why

It's easy to lose track of what you've started. A note on your phone can hold a
list of titles, but it can't count your progress, show statistics or tell you
that a new episode is out. Backlog keeps everything in one place.

## Planned features

- Track movies, TV series (episodes) and games (hours).
- Give each title a status, progress, score and review.
- Fill in title details automatically from public APIs.
- See statistics about what you finish and enjoy.
- Share your list and follow friends.
- Get notified when a new episode, movie or game is released.

## Getting started

You need [uv](https://docs.astral.sh/uv/).

Install the dependencies:

```bash
uv sync
```

Run the app (for now it only prints its version):

```bash
uv run backlog
```

## Development

Run the tests:

```bash
uv run pytest
```

Check code style and types:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
```
