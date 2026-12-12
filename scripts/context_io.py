"""Fixed relative paths and conservative, local-only file access."""

import os
from pathlib import Path
from contextlib import contextmanager


def checked(root: Path, name: str) -> Path:
    """Reject path escapes and symlinks, including dangling parent links."""
    rel = Path(name)
    if not rel.parts or rel.is_absolute() or ".." in rel.parts:
        raise ValueError("Expected a relative context path")
    if root.is_symlink():
        raise ValueError("Unexpected context root link")
    path = root
    for part in rel.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Context paths must not follow symbolic links")
    if path.exists() and not path.is_file():
        raise ValueError("Expected a regular context file")
    return path


@contextmanager
def locked_log(path: Path):
    """Serialize cooperating writers. No additional lock or snapshot files."""
    try:
        import fcntl
    except ImportError:
        raise ValueError("Write requires POSIX advisory locks. Preview is available.") from None
    fd = os.open(path, os.O_RDWR | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "r+", encoding="utf-8") as stream:
        fcntl.flock(fd, fcntl.LOCK_EX)
        info = os.fstat(fd)
        if info.st_nlink != 1 or not os.path.samestat(info, path.stat()):
            raise ValueError("Log changed or has multiple links")
        yield stream
        stream.flush()
        os.fsync(fd)
