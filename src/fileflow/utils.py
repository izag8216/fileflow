"""Utility helpers for path resolution, date formatting, and safe moves."""

import os
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict


def resolve_path(path_str: str) -> Path:
    """Resolve ~ and environment variables to absolute Path."""
    expanded = os.path.expandvars(os.path.expanduser(path_str))
    return Path(expanded).resolve()


def format_path_pattern(path_pattern: str, file_path: Path, now: datetime = None) -> Path:
    """Replace placeholders in a path pattern with actual values.

    Placeholders:
        {YYYY}      -> year (4 digits)
        {MM}        -> month (2 digits)
        {DD}        -> day (2 digits)
        {timestamp} -> YYYYMMDD_HHMMSS
        {stem}      -> filename without extension
        {ext}       -> extension including dot
        {name}      -> full filename
    """
    if now is None:
        now = datetime.now()

    # Prefer file modification time for date placeholders
    try:
        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
    except OSError:
        mtime = now

    mapping: Dict[str, str] = {
        "YYYY": mtime.strftime("%Y"),
        "MM": mtime.strftime("m"),
        "DD": mtime.strftime("d"),
        "timestamp": mtime.strftime("%Y%m%d_%H%M%S"),
        "stem": file_path.stem,
        "ext": file_path.suffix,
        "name": file_path.name,
    }

    result = path_pattern
    for key, val in mapping.items():
        result = result.replace(f"{{{key}}}", val)

    return resolve_path(result)


def safe_move(src: Path, dst: Path, dry_run: bool = False) -> Path:
    """Move src to dst, handling name collisions by appending a counter.

    Returns the actual destination path.
    """
    dst = resolve_path(dst)
    if dry_run:
        return dst

    dst.parent.mkdir(parents=True, exist_ok=True)

    if not dst.exists():
        shutil.move(str(src), str(dst))
        return dst

    # Handle collision
    stem = dst.stem
    suffix = dst.suffix
    parent = dst.parent
    counter = 1
    while True:
        new_name = f"{stem}_{counter}{suffix}"
        candidate = parent / new_name
        if not candidate.exists():
            shutil.move(str(src), str(candidate))
            return candidate
        counter += 1


def matches_extension(file_path: Path, extensions: list) -> bool:
    """Check if file extension (case-insensitive) is in the list."""
    ext_lower = file_path.suffix.lower()
    return ext_lower in [e.lower() for e in extensions]


def matches_pattern(file_path: Path, patterns: list) -> bool:
    """Check if filename matches any glob pattern."""
    for pat in patterns:
        if file_path.match(pat):
            return True
    return False


def matches_regex(file_path: Path, regex: str) -> bool:
    """Check if filename matches regex."""
    return bool(re.search(regex, file_path.name))


def matches_older_than(file_path: Path, days: int) -> bool:
    """Check if file is older than N days."""
    try:
        mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
        delta = datetime.now() - mtime
        return delta.days >= days
    except OSError:
        return False
