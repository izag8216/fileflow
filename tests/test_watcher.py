"""Tests for watcher components (mocked)."""

import tempfile
from pathlib import Path

from fileflow.watcher import SortEventHandler, WatcherDaemon


class TestWatcher:
    def test_event_handler_pending(self):
        with tempfile.TemporaryDirectory() as d:
            rules = Path(d) / "rules.yml"
            rules.write_text(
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
            handler = SortEventHandler(rules, dry_run=True, delay=10.0)
            file_path = Path(d) / "new.txt"
            file_path.write_text("hello")
            handler.on_created(type("Event", (), {"src_path": str(file_path), "is_directory": False})())
            assert file_path in handler._pending
            # Since delay is huge, process_pending should not process yet
            handler.process_pending()
            assert file_path in handler._pending

    def test_watcher_daemon_init(self):
        with tempfile.TemporaryDirectory() as d:
            rules = Path(d) / "rules.yml"
            rules.write_text(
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
            daemon = WatcherDaemon(Path(d), rules, dry_run=True)
            assert daemon.delay == 2.0
            daemon.observer.start()
            daemon.stop()
