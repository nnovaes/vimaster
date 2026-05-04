from __future__ import annotations

import threading
from pathlib import Path
from typing import TYPE_CHECKING

from watchdog.events import FileModifiedEvent, FileSystemEventHandler
from watchdog.observers import Observer

if TYPE_CHECKING:
    from .app import VimasterApp

_DEFAULT_LOG_PATH = Path.home() / ".vimaster" / "events.log"


class _Handler(FileSystemEventHandler):
    def __init__(self, callback) -> None:
        super().__init__()
        self._callback = callback

    def on_modified(self, event: FileModifiedEvent) -> None:
        if not event.is_directory:
            self._callback(event.src_path)


class FileWatcher:
    """Watches ~/.vimaster/events.log for new motion entries appended by the
    Neovim plugin. Each new line is delivered as a MotionDetected message to
    the Textual app via post_message() (thread-safe).
    """

    def __init__(
        self,
        app: "VimasterApp",
        log_path: Path = _DEFAULT_LOG_PATH,
    ) -> None:
        self._app = app
        self._log_path = log_path
        self._offset: int = 0
        self._observer: Observer | None = None
        self._lock = threading.Lock()

    def start(self) -> None:
        self._log_path.parent.mkdir(parents=True, exist_ok=True)
        self._log_path.touch()
        # Skip any pre-existing content so we don't replay old events on startup
        self._offset = self._log_path.stat().st_size

        handler = _Handler(self._on_file_event)
        self._observer = Observer()
        self._observer.schedule(handler, str(self._log_path.parent), recursive=False)
        self._observer.start()

    def stop(self) -> None:
        if self._observer is not None:
            self._observer.stop()
            self._observer.join()
            self._observer = None

    def _on_file_event(self, src_path: str) -> None:
        if src_path != str(self._log_path):
            return
        with self._lock:
            try:
                with open(self._log_path) as f:
                    f.seek(self._offset)
                    for raw_line in f:
                        name = raw_line.strip()
                        if name:
                            from .app import MotionDetected  # avoid circular at module level
                            self._app.post_message(MotionDetected(name))
                    self._offset = f.tell()
            except OSError:
                pass  # log file was rotated or deleted — harmless, next event will reset
