import json
import pytest
from pathlib import Path

from vimaster.state import StateManager
from vimaster.curriculum import ORDERED_MOTIONS


@pytest.fixture
def tmp_state(tmp_path):
    return StateManager(data_dir=tmp_path)


def test_initial_state_creates_file(tmp_path):
    sm = StateManager(data_dir=tmp_path)
    assert (tmp_path / "stats.json").exists()


def test_record_press_increments(tmp_state):
    tmp_state.record_press("j")
    assert tmp_state.get_press_count("j") == 1


def test_graduation_at_threshold(tmp_state):
    motion = next(m for m in ORDERED_MOTIONS if m.name == "j")
    for _ in range(motion.graduation_count - 1):
        graduated = tmp_state.record_press("j")
        assert not graduated
    graduated = tmp_state.record_press("j")
    assert graduated


def test_window_advances_after_graduation(tmp_state):
    # Graduate the first motion in the curriculum (h)
    first = ORDERED_MOTIONS[0]
    for _ in range(first.graduation_count):
        tmp_state.record_press(first.name)
    window = tmp_state.get_active_window()
    # Window should now start at index 1
    assert window[0].name == ORDERED_MOTIONS[1].name


def test_window_is_ten_motions(tmp_state):
    assert len(tmp_state.get_active_window()) == 10


def test_unknown_motion_is_ignored(tmp_state):
    result = tmp_state.record_press("zzz_not_a_motion")
    assert result is False


def test_graduated_motion_does_not_re_graduate(tmp_state):
    first = ORDERED_MOTIONS[0]
    for _ in range(first.graduation_count):
        tmp_state.record_press(first.name)
    # Extra presses after graduation
    result = tmp_state.record_press(first.name)
    assert result is False


def test_atomic_save(tmp_path):
    sm = StateManager(data_dir=tmp_path)
    sm.record_press("h")
    # Reload from disk and verify persistence
    sm2 = StateManager(data_dir=tmp_path)
    assert sm2.get_press_count("h") == 1


def test_reset_clears_state(tmp_state):
    tmp_state.record_press("j")
    tmp_state.reset()
    assert tmp_state.get_press_count("j") == 0
    assert tmp_state._state["active_window_start"] == 0


def test_get_progress_before_graduation(tmp_state):
    tmp_state.record_press("j")
    tmp_state.record_press("j")
    count, total = tmp_state.get_progress("j")
    assert count == 2
    assert total == 15


def test_get_progress_after_graduation(tmp_path):
    sm = StateManager(data_dir=tmp_path)
    first = ORDERED_MOTIONS[0]
    for _ in range(first.graduation_count):
        sm.record_press(first.name)
    count, total = sm.get_progress(first.name)
    assert count == total  # fully graduated


def test_total_graduated_count(tmp_path):
    sm = StateManager(data_dir=tmp_path)
    assert sm.total_graduated() == 0
    first = ORDERED_MOTIONS[0]
    for _ in range(first.graduation_count):
        sm.record_press(first.name)
    assert sm.total_graduated() == 1
