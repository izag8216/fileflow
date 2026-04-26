"""Additional tests for edge cases and error paths."""

import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from fileflow.rules import load_rules, validate_rules_file
from fileflow.utils import format_path_pattern, matches_older_than


class TestRulesErrors:
    def test_load_not_dict(self, tmp_path):
        p = tmp_path / "bad.yml"
        p.write_text("- just a list", encoding="utf-8")
        with pytest.raises(ValueError, match="mapping"):
            load_rules(p)

    def test_load_rules_not_list(self, tmp_path):
        p = tmp_path / "bad.yml"
        p.write_text("rules: hello", encoding="utf-8")
        with pytest.raises(ValueError, match="list"):
            load_rules(p)

    def test_load_rule_not_dict(self, tmp_path):
        p = tmp_path / "bad.yml"
        p.write_text('rules:\n  - "not a dict"', encoding="utf-8")
        with pytest.raises(ValueError, match="mapping"):
            load_rules(p)

    def test_validate_file_missing_keys(self, tmp_path):
        p = tmp_path / "bad.yml"
        p.write_text(
            'rules:\n  - name: "Bad"\n    match:\n      extensions: [".txt"]',
            encoding="utf-8",
        )
        assert validate_rules_file(p) is False

    def test_mime_prefix_skipped_without_magic(self, tmp_path):
        p = tmp_path / "rules.yml"
        p.write_text(
            """
version: "1.0"
rules:
  - name: "Mime"
    match:
      mime_prefix: "image/"
    action:
      move: "~/Pics/"
""",
            encoding="utf-8",
        )
        rules = load_rules(p)
        from fileflow.rules import find_matching_rule

        # Should not crash even if python-magic is not installed
        result = find_matching_rule(tmp_path / "fake.png", rules)
        # No match because mime check fails silently
        assert result is None


class TestUtilsErrors:
    def test_format_path_pattern_oserror(self, tmp_path):
        f = tmp_path / "x.txt"
        f.write_text("a")
        with patch("fileflow.utils.os.stat", side_effect=OSError("fail")):
            # Should not crash; falls back to now=datetime.now() inside except
            result = format_path_pattern("~/Docs/{stem}{ext}", f)
            assert result.name == "x.txt"

    def test_matches_older_than_oserror(self, tmp_path):
        f = tmp_path / "x.txt"
        f.write_text("a")
        with patch("fileflow.utils.os.stat", side_effect=OSError("fail")):
            assert matches_older_than(f, 30) is False
