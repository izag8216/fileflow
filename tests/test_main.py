"""Tests for __main__ entry point."""

from click.testing import CliRunner

from fileflow.cli import cli


def test_main_entry():
    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "fileflow" in result.output
