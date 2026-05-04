import json
import os
from datetime import datetime, timezone
from pathlib import Path

from .curriculum import MOTION_BY_NAME, ORDERED_MOTIONS, Motion

_DEFAULT_DATA_DIR = Path.home() / ".vimaster"
_SCHEMA_VERSION = 1


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _default_state() -> dict:
    return {
        "schema_version": _SCHEMA_VERSION,
        "created_at": _now_iso(),
        "last_updated": _now_iso(),
        "total_sessions": 0,
        "active_window_start": 0,
        "motions": {},
    }


def _default_motion_entry(curriculum_index: int) -> dict:
    return {
        "press_count": 0,
        "graduated": False,
        "graduated_at": None,
        "curriculum_index": curriculum_index,
    }


class StateManager:
    def __init__(self, data_dir: Path = _DEFAULT_DATA_DIR) -> None:
        self._data_dir = data_dir
        self._stats_path = data_dir / "stats.json"
        self._state: dict = {}
        self.load()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def load(self) -> None:
        self._data_dir.mkdir(parents=True, exist_ok=True)
        if not self._stats_path.exists():
            self._state = _default_state()
            self.save()
            return

        with open(self._stats_path) as f:
            data = json.load(f)

        # Schema migration hook
        if data.get("schema_version", 0) < _SCHEMA_VERSION:
            data = self._migrate(data)

        self._state = data

    def save(self) -> None:
        self._state["last_updated"] = _now_iso()
        tmp = self._stats_path.with_suffix(".json.tmp")
        with open(tmp, "w") as f:
            json.dump(self._state, f, indent=2)
        os.replace(tmp, self._stats_path)

    def _migrate(self, data: dict) -> dict:
        # Future migrations go here. For now, just stamp the version.
        data["schema_version"] = _SCHEMA_VERSION
        return data

    # ------------------------------------------------------------------
    # Read helpers
    # ------------------------------------------------------------------

    def _ensure_motion(self, name: str) -> None:
        if name not in self._state["motions"]:
            idx = next(
                (i for i, m in enumerate(ORDERED_MOTIONS) if m.name == name), -1
            )
            self._state["motions"][name] = _default_motion_entry(idx)

    def get_active_window(self) -> list[Motion]:
        start = self._state["active_window_start"]
        return ORDERED_MOTIONS[start : start + 10]

    def get_progress(self, name: str) -> tuple[int, int]:
        """Return (presses_toward_graduation, graduation_count)."""
        self._ensure_motion(name)
        entry = self._state["motions"][name]
        motion = MOTION_BY_NAME.get(name)
        grad_count = motion.graduation_count if motion else 15
        if entry["graduated"]:
            return grad_count, grad_count
        count = entry["press_count"] % grad_count
        return count, grad_count

    def get_press_count(self, name: str) -> int:
        self._ensure_motion(name)
        return self._state["motions"][name]["press_count"]

    def total_graduated(self) -> int:
        return sum(
            1 for e in self._state["motions"].values() if e["graduated"]
        )

    # ------------------------------------------------------------------
    # Mutations
    # ------------------------------------------------------------------

    def record_press(self, name: str) -> bool:
        """Increment press count. Returns True if this press caused graduation."""
        if name not in MOTION_BY_NAME:
            return False  # unknown motion — ignore

        self._ensure_motion(name)
        entry = self._state["motions"][name]

        if entry["graduated"]:
            self.save()
            return False

        motion = MOTION_BY_NAME[name]
        entry["press_count"] += 1

        graduated = entry["press_count"] >= motion.graduation_count
        if graduated:
            entry["graduated"] = True
            entry["graduated_at"] = _now_iso()
            # Slide the window forward to the next non-graduated motion
            self._advance_window()

        self.save()
        return graduated

    def _advance_window(self) -> None:
        start = self._state["active_window_start"]
        # Find next non-graduated slot beyond current window
        # The window covers [start, start+10). Graduation happened at start,
        # so bump start by 1 (the graduated motion was at position start).
        self._state["active_window_start"] = start + 1

    def increment_sessions(self) -> None:
        self._state["total_sessions"] += 1
        self.save()

    def reset(self) -> None:
        self._state = _default_state()
        self.save()

    # ------------------------------------------------------------------
    # Stats dump (for CLI)
    # ------------------------------------------------------------------

    def all_motion_stats(self) -> list[dict]:
        rows = []
        for i, motion in enumerate(ORDERED_MOTIONS):
            entry = self._state["motions"].get(motion.name, _default_motion_entry(i))
            rows.append(
                {
                    "rank": i + 1,
                    "name": motion.name,
                    "display": motion.display,
                    "description": motion.description,
                    "category": motion.category,
                    "press_count": entry["press_count"],
                    "graduated": entry["graduated"],
                    "graduated_at": entry["graduated_at"],
                }
            )
        return rows
