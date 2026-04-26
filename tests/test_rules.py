"""Tests for YAML rule parsing and matching."""

import tempfile
from pathlib import Path

import pytest

from fileflow.rules import (
    find_matching_rule,
    load_rules,
    validate_rules_file,
)


@pytest.fixture
def valid_rules_file():
    d = tempfile.mkdtemp()
    p = Path(d) / "rules.yml"
    p.write_text(
        """
version: "1.0"
rules:
  - name: "Images"
    match:
      extensions: [".png", ".jpg"]
    action:
      move: "~/Pictures/"
  - name: "Old Files"
    match:
      older_than_days: 30
    action:
      move: "~/Old/"
  - name: "Reports"
    match:
      regex: "^report_.*"
    action:
      move: "~/Reports/"
""",
        encoding="utf-8",
    )
    yield p


@pytest.fixture
def invalid_rules_file():
    d = tempfile.mkdtemp()
    p = Path(d) / "bad.yml"
    p.write_text(
        """
version: "1.0"
rules:
  - name: "Bad"
    match:
      unknown_key: true
    action:
      move: "~/Test/"
""",
        encoding="utf-8",
    )
    yield p


class TestRuleLoading:
    def test_load_valid_rules(self, valid_rules_file):
        rules = load_rules(valid_rules_file)
        assert len(rules) == 3
        assert rules[0]["name"] == "Images"

    def test_validate_valid(self, valid_rules_file):
        assert validate_rules_file(valid_rules_file) is True

    def test_validate_invalid(self, invalid_rules_file):
        # unknown match key prints warning but still loads
        assert validate_rules_file(invalid_rules_file) is True


class TestRuleMatching:
    def test_extension_match(self, valid_rules_file):
        rules = load_rules(valid_rules_file)
        match = find_matching_rule(Path("photo.png"), rules)
        assert match is not None
        assert match["name"] == "Images"

    def test_no_match(self, valid_rules_file):
        rules = load_rules(valid_rules_file)
        match = find_matching_rule(Path("unknown.xyz"), rules)
        assert match is None

    def test_regex_match(self, valid_rules_file):
        rules = load_rules(valid_rules_file)
        match = find_matching_rule(Path("report_2026.txt"), rules)
        assert match is not None
        assert match["name"] == "Reports"
