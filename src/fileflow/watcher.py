"""Watchdog-based daemon for auto-sorting."""

import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from fileflow.sorter import Sorter
from fileflow.utils import resolve_path


class SortEventHandler(FileSystemEventHandler):
    def __init__(self, rules_path: Path, dry_run: bool = False, delay: float = 2.0):
        self.rules_path = rules_path
        self.dry_run = dry_run
        self.delay = delay
        self._pending = {}

    def on_created(self, event):
        if event.is_directory:
            return
        file_path = Path(event.src_path)
        # Debounce: wait a bit in case file is still being written
        self._pending[file_path] = time.time()

    def on_modified(self, event):
        if event.is_directory:
            return
        file_path = Path(event.src_path)
        self._pending[file_path] = time.time()

    def process_pending(self):
        now = time.time()
        ready = [
            p for p, t in list(self._pending.items()) if now - t >= self.delay
        ]
        for file_path in ready:
            del self._pending[file_path]
            if not file_path.exists():
                continue
            sorter = Sorter(self.rules_path, dry_run=self.dry_run)
            sorter._process_file(file_path)


class WatcherDaemon:
    def __init__(self, target_dir: Path, rules_path: Path, dry_run: bool = False, delay: float = 2.0):
        self.target_dir = resolve_path(target_dir)
        self.rules_path = resolve_path(rules_path)
        self.dry_run = dry_run
        self.delay = delay
        self.observer = Observer()
        self.handler = SortEventHandler(self.rules_path, dry_run=dry_run, delay=delay)

    def start(self):
        self.observer.schedule(self.handler, str(self.target_dir), recursive=False)
        self.observer.start()
        try:
            while True:
                time.sleep(1)
                self.handler.process_pending()
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        self.observer.stop()
        self.observer.join()
