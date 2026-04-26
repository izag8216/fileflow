"""Tests for utility functions."""

import os
import tempfile
from datetime import datetime
from pathlib import Path

from fileflow.utils import (
    format_path_pattern,
    matches_extension,
    matches_older_than,
    matches_pattern,
    matches_regex,
    resolve_path,
    safe_move,
)


class TestUtils:
    def test_resolve_path_expands_tilde(self):
        p = resolve_path("~/test_fileflow")
        assert str(p).startswith(str(Path.home()))

    def test_format_path_pattern(self, tmp_path):
        f = tmp_path / "example.txt"
        f.write_text("hello")
        result = format_path_pattern("~/Docs/{stem}{ext}", f)
        assert result.name == "example.txt"
        assert "Docs" in str(result)

    def test_safe_move(self, tmp_path):
        src = tmp_path / "a.txt"
        src.write_text("hello")
        dst = tmp_path / "b.txt"
        actual = safe_move(src, dst)
        assert actual == dst
        assert dst.exists()
        assert not src.exists()

    def test_safe_move_collision(self, tmp_path):
        src = tmp_path / "a.txt"
        src.write_text("hello")
        (tmp_path / "b.txt").write_text("exists")
        actual = safe_move(src, tmp_path / "b.txt")
        assert actual.name == "b_1.txt"

    def test_matches_extension(self):
        assert matches_extension(Path("photo.PNG"), [".png"])
        assert not matches_extension(Path("photo.txt"), [".png"])

    def test_matches_pattern(self):
        assert matches_pattern(Path("report_2026.txt"), ["report_*"])
        assert not matches_pattern(Path("memo.txt"), ["report_*"])

    def test_matches_regex(self):
        assert matches_regex(Path("report_daily.txt"), r"^report_.*")
        assert not matches_regex(Path("daily_report.txt"), r"^report_.*")

    def test_matches_older_than(self, tmp_path):
        old = tmp_path / "old.txt"
        old.write_text("x")
        # Set mtime to 60 days ago
        past = datetime.now().timestamp() - 60 * 86400
        os.utime(str(old), (past, past))
        assert matches_older_than(old, 30)

        new = tmp_path / "new.txt"
        new.write_text("y")
        assert not matches_older_than(new, 30)
