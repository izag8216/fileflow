"""Additional sorter tests for copy and delete actions."""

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
def copy_rules_file(temp_dir):
    rules = temp_dir / "copy_rules.yml"
    rules.write_text(
        f"""
version: "1.0"
rules:
  - name: "CopyTxt"
    match:
      extensions: [".txt"]
    action:
      copy: "{temp_dir}/Backup/"
""",
        encoding="utf-8",
    )
    return rules


@pytest.fixture
def delete_rules_file(temp_dir):
    rules = temp_dir / "delete_rules.yml"
    rules.write_text(
        f"""
version: "1.0"
rules:
  - name: "DelTmp"
    match:
      extensions: [".tmp"]
    action:
      delete: true
""",
        encoding="utf-8",
    )
    return rules


class TestSorterCopyDelete:
    def test_copy_action(self, temp_dir, copy_rules_file):
        (temp_dir / "a.txt").write_text("hello")
        db = Path(tempfile.mkdtemp()) / "hist.db"
        sorter = Sorter(copy_rules_file, dry_run=False, history=History(db_path=db))
        result = sorter.sort_directory(temp_dir)
        assert result["stats"]["moved"] == 1
        assert (temp_dir / "a.txt").exists()
        assert (temp_dir / "Backup" / "a.txt").exists()

    def test_copy_dry_run(self, temp_dir, copy_rules_file):
        (temp_dir / "a.txt").write_text("hello")
        db = Path(tempfile.mkdtemp()) / "hist.db"
        sorter = Sorter(copy_rules_file, dry_run=True, history=History(db_path=db))
        result = sorter.sort_directory(temp_dir)
        assert result["stats"]["moved"] == 0
        assert not (temp_dir / "Backup" / "a.txt").exists()

    def test_delete_action(self, temp_dir, delete_rules_file):
        (temp_dir / "old.tmp").write_text("temp")
        db = Path(tempfile.mkdtemp()) / "hist.db"
        sorter = Sorter(delete_rules_file, dry_run=False, history=History(db_path=db))
        result = sorter.sort_directory(temp_dir)
        assert result["stats"]["moved"] == 1
        assert not (temp_dir / "old.tmp").exists()

    def test_delete_dry_run(self, temp_dir, delete_rules_file):
        (temp_dir / "old.tmp").write_text("temp")
        db = Path(tempfile.mkdtemp()) / "hist.db"
        sorter = Sorter(delete_rules_file, dry_run=True, history=History(db_path=db))
        result = sorter.sort_directory(temp_dir)
        assert result["stats"]["moved"] == 0
        assert (temp_dir / "old.tmp").exists()

    def test_rename_action(self, temp_dir):
        rules = temp_dir / "rename_rules.yml"
        rules.write_text(
            f"""
version: "1.0"
rules:
  - name: "Ren"
    match:
      extensions: [".txt"]
    action:
      move: "{temp_dir}/Out/"
      rename: "{{stem}}_backup{{ext}}"
""",
            encoding="utf-8",
        )
        (temp_dir / "a.txt").write_text("hello")
        db = Path(tempfile.mkdtemp()) / "hist.db"
        sorter = Sorter(rules, dry_run=False, history=History(db_path=db))
        sorter.sort_directory(temp_dir)
        assert (temp_dir / "Out" / "a_backup.txt").exists()
