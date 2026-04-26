"""Tests for CLI commands using Click's test runner."""

import tempfile
from pathlib import Path

from click.testing import CliRunner

from fileflow.cli import cli


class TestCli:
    def test_version(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "fileflow" in result.output

    def test_validate_valid(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            Path("rules.yml").write_text(
                """
version: "1.0"
rules:
  - name: "Test"
    match:
      extensions: [".txt"]
    action:
      move: "~/Test/"
""",
                encoding="utf-8",
            )
            result = runner.invoke(cli, ["validate", "rules.yml"])
            assert result.exit_code == 0
            assert "valid" in result.output.lower()

    def test_validate_invalid(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            Path("bad.yml").write_text("this is not yaml: [", encoding="utf-8")
            result = runner.invoke(cli, ["validate", "bad.yml"])
            assert result.exit_code != 0

    def test_template_list(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["template-list"])
        assert result.exit_code == 0
        assert "developer" in result.output

    def test_template_generate(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            result = runner.invoke(cli, ["template", "--preset", "developer", "--output", "rules.yml"])
            assert result.exit_code == 0
            assert Path("rules.yml").exists()

    def test_sort_dry_run(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            Path("dl").mkdir()
            Path("dl/a.txt").write_text("a")
            Path("rules.yml").write_text(
                """
version: "1.0"
rules:
  - name: "Txt"
    match:
      extensions: [".txt"]
    action:
      move: "./out/"
""",
                encoding="utf-8",
            )
            result = runner.invoke(cli, ["sort", "dl", "--rules", "rules.yml", "--dry-run"])
            assert result.exit_code == 0
            assert "DRY-RUN" in result.output or "Summary" in result.output

    def test_history_empty(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            # Use a temp history db
            result = runner.invoke(cli, ["history", "--limit", "5"])
            assert result.exit_code == 0

    def test_undo_empty(self):
        runner = CliRunner()
        with runner.isolated_filesystem():
            result = runner.invoke(cli, ["undo", "--last", "1"])
            assert result.exit_code == 0
            assert "Nothing to undo" in result.output or "undo" in result.output.lower()
