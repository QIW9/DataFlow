"""File creation helpers for operators returning paths to per-record artifacts."""

from contextlib import contextmanager
from itertools import count
from pathlib import Path


@contextmanager
def open_unique_output(path, *, binary=False):
    """Keep the requested name if available, otherwise claim a numbered sibling.

    Exclusive creation also covers existing files, concurrent writers and
    collisions across separate calls to an operator.
    """
    path = Path(path)
    for number in count(1):
        candidate = path if number == 1 else path.with_name(
            f"{path.stem}_{number}{path.suffix}"
        )
        try:
            stream = candidate.open("xb" if binary else "x", encoding=None if binary else "utf-8")
        except FileExistsError:
            continue
        try:
            with stream:
                yield stream
        except BaseException:
            candidate.unlink(missing_ok=True)
            raise
        return
