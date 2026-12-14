import os
from collections.abc import Iterator
from pathlib import Path

DEAFAULT_IGNORED_DIRS: frozenset[str] = frozenset({
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    "node_modules",
    "build",
    "dist",
    "target",
    ".idea",
    ".vscode",
    "bin",
    "obj",
})


# useful because we want to skip binary files, for the simple reason that we will open files in UTF-8 (I might change it later :))
def is_binary_file(path: Path, sample_size = 1024) -> bool:
    try:
        with path.open("rb") as f:
            chunk = f.read(sample_size)
        return b"\x00" in chunk
    except OSError:
        return True

# will allow us to iterate through the files outside using the iterator of the paths.
def scan_rep(root: Path, ignored_dirs = DEAFAULT_IGNORED_DIRS) -> Iterator[Path]:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError(f"not a valid dir {root}")
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in ignored_dirs]    # sort dirnames and remove all the directories which need to be ignored
        current_dir = Path(dirpath)
        for f_name in sorted(filenames):
            file_path = current_dir / f_name
            if file_path.is_symlink() or is_binary_file(file_path):             # a symlink is a file that points to another, we don't need to check it, and binary files are skipped.
                continue
            yield file_path