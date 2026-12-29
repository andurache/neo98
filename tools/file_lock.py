# SPDX-License-Identifier: GPL-2.0-or-later
"""Small cross-platform advisory file locks used by build and host tools."""
from contextlib import contextmanager
import os
from pathlib import Path
import sys


def _open_lock(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = path.open("a+b")
    if os.name == "nt" and stream.seek(0, os.SEEK_END) == 0:
        stream.write(b"\\0")
        stream.flush()
    stream.seek(0)
    return stream


@contextmanager
def exclusive_lock(path):
    """Hold an exclusive process lock until the context exits."""
    with _open_lock(path) as stream:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                stream.seek(0)
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)


def is_locked(path):
    """Return whether another process currently holds the exclusive lock."""
    with _open_lock(path) as stream:
        if os.name == "nt":
            import msvcrt
            try:
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                return True
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            return False
        import fcntl
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return True
        fcntl.flock(stream, fcntl.LOCK_UN)
        return False
