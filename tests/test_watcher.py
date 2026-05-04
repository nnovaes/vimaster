import time
from pathlib import Path
from unittest.mock import MagicMock, call

import pytest

from vimaster.watcher import FileWatcher


@pytest.fixture
def log_file(tmp_path):
    p = tmp_path / "events.log"
    return p


def _make_watcher(log_file):
    """Create a FileWatcher with a mock app."""
    mock_app = MagicMock()
    watcher = FileWatcher(app=mock_app, log_path=log_file)
    return watcher, mock_app


def test_start_creates_log_file(tmp_path):
    log = tmp_path / "events.log"
    watcher, _ = _make_watcher(log)
    watcher.start()
    watcher.stop()
    assert log.exists()


def test_skips_pre_existing_content(tmp_path):
    log = tmp_path / "events.log"
    log.write_text("j\nk\n")
    watcher, mock_app = _make_watcher(log)
    watcher.start()
    # Append new content
    with open(log, "a") as f:
        f.write("w\n")
    time.sleep(0.3)
    watcher.stop()
    # Only 'w' should be posted, not j or k
    calls = [c.args[0].motion_name for c in mock_app.post_message.call_args_list]
    assert calls == ["w"]


def test_new_lines_posted_as_messages(tmp_path):
    log = tmp_path / "events.log"
    watcher, mock_app = _make_watcher(log)
    watcher.start()
    with open(log, "a") as f:
        f.write("j\n")
        f.flush()
    time.sleep(0.3)
    with open(log, "a") as f:
        f.write("k\n")
        f.flush()
    time.sleep(0.3)
    watcher.stop()

    calls = [c.args[0].motion_name for c in mock_app.post_message.call_args_list]
    assert "j" in calls
    assert "k" in calls


def test_blank_lines_ignored(tmp_path):
    log = tmp_path / "events.log"
    watcher, mock_app = _make_watcher(log)
    watcher.start()
    with open(log, "a") as f:
        f.write("\n\n  \nj\n")
        f.flush()
    time.sleep(0.3)
    watcher.stop()

    calls = [c.args[0].motion_name for c in mock_app.post_message.call_args_list]
    assert calls == ["j"]


def test_stop_is_idempotent(tmp_path):
    log = tmp_path / "events.log"
    watcher, _ = _make_watcher(log)
    watcher.start()
    watcher.stop()
    watcher.stop()  # should not raise
