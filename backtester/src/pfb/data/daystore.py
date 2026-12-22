"""The folder day-input tables are read from: [day_store] root of config/paths.toml.

store_root() gives the resolved folder; it must be an existing absolute directory that neither lies in nor
contains a tree the paths file names as read-only (the bar-store roots, the upstream checkout).
resolve_in_store() turns a table's relative path into an absolute one and refuses anything that leaves the
root. Nothing here writes.
"""

from __future__ import annotations

import re
import tomllib
from collections.abc import Mapping
from pathlib import Path, PurePosixPath

from pfb.data.paths import DEFAULT_PATHS_TOML

STORE_SECTION = "day_store"
READ_ONLY_KEYS = (("stores", "research"), ("stores", "step2"), ("stores", "hist"), ("upstream", "root"))
_FIRST_PART_RE = re.compile(r"^[a-z0-9][a-z0-9_]{0,63}$")


class DayStoreError(ValueError):
    """The day-store root or a path in it is refused (not configured, missing, or outside the root)."""


def _read_only_trees(table: Mapping[str, object]) -> tuple[Path, ...]:
    """The read-only roots the paths file names (absolute string values only)."""
    found: list[Path] = []
    for section, key in READ_ONLY_KEYS:
        block = table.get(section)
        value = block.get(key) if isinstance(block, dict) else None
        if isinstance(value, str) and value and Path(value).is_absolute():
            found.append(Path(value).resolve())
    return tuple(found)


def store_root(paths_toml: Path = DEFAULT_PATHS_TOML) -> Path:
    """The resolved [day_store] root of config/paths.toml (see module)."""
    if not paths_toml.is_file():
        raise DayStoreError(f"{paths_toml}: not found (copy config/paths.example.toml)")
    with paths_toml.open("rb") as handle:
        table = tomllib.load(handle)
    block = table.get(STORE_SECTION)
    value = block.get("root") if isinstance(block, dict) else None
    if not isinstance(value, str) or not value:
        raise DayStoreError(f"{paths_toml}: [{STORE_SECTION}] root must be a non-empty string")
    configured = Path(value)
    if not configured.is_absolute() or not configured.is_dir():
        raise DayStoreError(f"[{STORE_SECTION}] root {configured} is not an existing absolute directory")
    root = configured.resolve()
    for tree in _read_only_trees(table):
        if root.is_relative_to(tree) or tree.is_relative_to(root):
            raise DayStoreError(f"[{STORE_SECTION}] root {root} overlaps the read-only tree {tree}")
    return root


def resolve_in_store(rel: str, *, root: Path | None = None) -> Path:
    """Absolute path of `rel` (posix, relative, plain lower-case first part); refused unless it lies under
    root."""
    base = store_root() if root is None else root.resolve()
    pure = PurePosixPath(rel)
    if pure.is_absolute() or not pure.parts or any(p in ("", ".", "..") for p in pure.parts):
        raise DayStoreError(f"store path {rel!r} must be relative, without '.' or '..'")
    if not _FIRST_PART_RE.match(pure.parts[0]):
        raise DayStoreError(f"store path {rel!r}: its first part must match {_FIRST_PART_RE.pattern}")
    target = (base / pure).resolve()
    if not target.is_relative_to(base) or target == base:
        raise DayStoreError(f"store path {rel!r} resolves to {target}, outside the root {base}")
    return target


__all__ = ["STORE_SECTION", "DayStoreError", "resolve_in_store", "store_root"]
