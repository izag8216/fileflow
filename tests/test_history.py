"""Tests for the history / undo system."""

import tempfile
from pathlib import Path

import pytest

from fileflow.history import History, Operation


@pytest.fixture
def history():
    db = Path(tempfile.mkdtemp()) / "test_history.db"
    return History(db_path=db)


class TestHistory:
    def test_record_and_get_recent(self, history):
        history.record(Path("/src/a.txt"), Path("/dst/a.txt"), "move")
        history.record(Path("/src/b.txt"), Path("/dst/b.txt"), "move")
        ops = history.get_recent(limit=10)
        assert len(ops) == 2
        assert ops[0].source == "/src/b.txt"

    def test_undoable_excludes_undone(self, history):
        history.record(Path("/src/x.txt"), Path("/dst/x.txt"), "move")
        ops = history.get_undoable(limit=10)
        assert len(ops) == 1

    def test_undo_last_requires_existing_files(self, history, tmp_path):
        src = tmp_path / "src.txt"
        dst = tmp_path / "dst.txt"
        src.write_text("hello")
        history.record(src, dst, "move")
        # manually simulate move
        dst.write_text(src.read_text())
        src.unlink()

        undone = history.undo_last(count=1)
        assert len(undone) == 1
        assert src.exists()
        assert not dst.exists()

    def test_export_json(self, history, tmp_path):
        history.record(Path("/src/a.txt"), Path("/dst/a.txt"), "move")
        out = tmp_path / "history.json"
        history.export_json(out)
        assert out.exists()
        assert "a.txt" in out.read_text()
