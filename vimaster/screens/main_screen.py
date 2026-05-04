from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Header

from ..curriculum import MOTION_BY_NAME, Motion
from ..widgets.motion_row import MotionRow
from ..widgets.status_bar import StatusBar


class MainScreen(Screen):
    """The main TUI screen: ranked list of 10 motions with progress bars."""

    DEFAULT_CSS = """
    MainScreen {
        background: $surface;
    }
    #motion-list {
        height: 1fr;
        padding: 1 2;
    }
    """

    BINDINGS = [
        ("q", "app.quit", "Quit"),
        ("r", "reset", "Reset"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self._session_presses = 0

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield self._build_motion_list()
        yield StatusBar()

    def _build_motion_list(self):
        from textual.containers import Vertical
        state = self.app.state  # type: ignore[attr-defined]
        window = state.get_active_window()
        rows = []
        start = state._state["active_window_start"]
        for i, motion in enumerate(window):
            count, _ = state.get_progress(motion.name)
            rows.append(MotionRow(rank=start + i + 1, motion=motion, initial_count=count))
        container = Vertical(*rows, id="motion-list")
        return container

    def on_mount(self) -> None:
        state = self.app.state  # type: ignore[attr-defined]
        status = self.query_one(StatusBar)
        status.graduated_count = state.total_graduated()
        status.total_motions = 30

    def handle_motion(
        self, name: str, count: int, total: int, graduated: bool
    ) -> None:
        """Called by VimasterApp.on_motion_detected — always on the asyncio thread."""
        self._session_presses += 1
        status = self.query_one(StatusBar)
        motion = MOTION_BY_NAME.get(name)
        status.last_motion = motion.display if motion else name
        status.session_count = self._session_presses

        # Find the MotionRow for this name and update it
        for row in self.query(MotionRow):
            if row._motion.name == name:
                row.count = count
                row.flash()
                break

        if graduated:
            status.graduated_count = self.app.state.total_graduated()  # type: ignore[attr-defined]
            self._slide_window()

    def _slide_window(self) -> None:
        """Remove the first MotionRow (just graduated) and append the next one."""
        state = self.app.state  # type: ignore[attr-defined]
        container = self.query_one("#motion-list")
        rows = list(self.query(MotionRow))
        if not rows:
            return

        # Mark graduated row before removing
        rows[0].graduate()

        def _do_slide() -> None:
            rows[0].remove()
            window = state.get_active_window()
            if len(window) >= 10:
                new_motion = window[9]  # the 10th (newly added) motion
                start = state._state["active_window_start"]
                new_rank = start + 9
                new_row = MotionRow(rank=new_rank, motion=new_motion, initial_count=0)
                container.mount(new_row)

        self.set_timer(0.5, _do_slide)

    def action_reset(self) -> None:
        self.app.push_screen("reset_confirm")  # type: ignore[attr-defined]
