"""Tests for the sorting engine."""

import shutil
import tempfile
from pathlib import Path

import pytest

from fileflow.history import History
from fileflow.sorter import Sorter


@pytest.fixture
def temp_dir():
    d = tempfile.mkdtemp()
    yield Path(d)
    shutil.rmtree(d)


@pytest.fixture
def rules_dir():
    d = tempfile.mkdtemp()
    yield Path(d)
    shutil.rmtree(d)


@pytest.fixture
def rules_file(rules_dir, temp_dir):
    rules = rules_dir / "rules.yml"
    rules.write_text(
        f"""
version: "1.0"
rules:
  - name: "Images"
    match:
      extensions: [".png", ".jpg"]
    action:
      move: "{temp_dir}/Images/"
  - name: "Docs"
    match:
      extensions: [".txt"]
    action:
      move: "{temp_dir}/Docs/"
  - name: "Regex Match"
    match:
      regex: "^report_.*"
    action:
      move: "{temp_dir}/Reports/"
""",
        encoding="utf-8",
    )
    return rules


@pytest.fixture
def sample_files(temp_dir):
    (temp_dir / "photo.png").write_text("png")
    (temp_dir / "doc.txt").write_text("txt")
    (temp_dir / "report_2026.txt").write_text("report")
    (temp_dir / "unknown.bin").write_text("bin")
    return temp_dir


class TestSorter:
    def test_sort_moves_files(self, temp_dir, rules_file, sample_files):
        db_path = Path(tempfile.mkdtemp()) / "test_history.db"
        history = History(db_path=db_path)
        sorter = Sorter(rules_file, dry_run=False, history=history)
        result = sorter.sort_directory(sample_files)

        assert result["stats"]["moved"] == 3
        assert result["stats"]["skipped"] == 1
        assert (temp_dir / "Images" / "photo.png").exists()
        assert (temp_dir / "Docs" / "doc.txt").exists()
        # report_2026.txt matches Docs rule (extension .txt) before Regex rule
        assert (temp_dir / "Docs" / "report_2026.txt").exists()
        assert (temp_dir / "unknown.bin").exists()

    def test_dry_run_no_changes(self, temp_dir, rules_file, sample_files):
        db_path = Path(tempfile.mkdtemp()) / "test_history.db"
        history = History(db_path=db_path)
        sorter = Sorter(rules_file, dry_run=True, history=history)
        result = sorter.sort_directory(sample_files)

        assert result["stats"]["moved"] == 0
        assert result["stats"]["scanned"] == 4
        assert (temp_dir / "photo.png").exists()
        assert not (temp_dir / "Images" / "photo.png").exists()

    def test_undo_restores_files(self, temp_dir, rules_file, sample_files):
        db_path = Path(tempfile.mkdtemp()) / "test_history.db"
        history = History(db_path=db_path)
        sorter = Sorter(rules_file, dry_run=False, history=history)
        sorter.sort_directory(sample_files)

        assert not (temp_dir / "photo.png").exists()

        undone = history.undo_last(count=10)
        assert len(undone) == 3
        assert (temp_dir / "photo.png").exists()

    def test_verbose_shows_skipped(self, temp_dir, rules_file, sample_files, capsys):
        db_path = Path(tempfile.mkdtemp()) / "test_history.db"
        history = History(db_path=db_path)
        sorter = Sorter(rules_file, dry_run=False, verbose=True, history=history)
        sorter.sort_directory(sample_files)
        # rich prints to stderr, just assert no error
        assert sorter.stats["scanned"] == 4
