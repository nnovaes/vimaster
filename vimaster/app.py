from __future__ import annotations

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.message import Message
from textual.screen import ModalScreen
from textual.widgets import Button, Label

from .state import StateManager
from .watcher import FileWatcher


class MotionDetected(Message):
    """Fired by FileWatcher when a new motion line appears in events.log."""

    def __init__(self, motion_name: str) -> None:
        super().__init__()
        self.motion_name = motion_name


class ResetConfirmScreen(ModalScreen):
    """Modal asking the user to confirm a full progress reset."""

    DEFAULT_CSS = """
    ResetConfirmScreen {
        align: center middle;
    }
    #dialog {
        width: 50;
        height: 10;
        border: round $warning;
        background: $surface;
        padding: 1 2;
    }
    #dialog Label {
        text-align: center;
        width: 100%;
        margin-bottom: 1;
    }
    #buttons {
        layout: horizontal;
        align: center middle;
        height: 3;
    }
    Button {
        margin: 0 1;
    }
    """

    def compose(self) -> ComposeResult:
        from textual.containers import Vertical, Horizontal
        with Vertical(id="dialog"):
            yield Label("Reset all progress?")
            yield Label("This cannot be undone.", classes="warning")
            with Horizontal(id="buttons"):
                yield Button("Reset", variant="error", id="confirm")
                yield Button("Cancel", variant="default", id="cancel")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "confirm":
            self.dismiss(True)
        else:
            self.dismiss(False)


class VimasterApp(App):
    """Root Textual application."""

    TITLE = "vimaster"
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("r", "reset", "Reset progress"),
        Binding("question_mark", "help", "Help", show=False),
    ]

    CSS = """
    Screen {
        background: $surface;
    }
    Header {
        background: $primary;
    }
    """

    def __init__(self) -> None:
        super().__init__()
        self.state = StateManager()
        self._watcher = FileWatcher(app=self)

    def compose(self) -> ComposeResult:
        from .screens.main_screen import MainScreen
        yield MainScreen()

    def on_mount(self) -> None:
        self.state.increment_sessions()
        self._watcher.start()

    def on_unmount(self) -> None:
        self._watcher.stop()
        self.state.save()

    async def on_motion_detected(self, event: MotionDetected) -> None:
        graduated = self.state.record_press(event.motion_name)
        count, total = self.state.get_progress(event.motion_name)
        try:
            from .screens.main_screen import MainScreen
            screen = self.query_one(MainScreen)
            screen.handle_motion(event.motion_name, count, total, graduated)
        except Exception:
            pass

    async def action_reset(self) -> None:
        def _on_result(confirmed: bool | None) -> None:
            if confirmed:
                self.state.reset()
                self.pop_screen()
                # Remount the main screen to show fresh state
                from .screens.main_screen import MainScreen
                self.push_screen(MainScreen())

        await self.push_screen(ResetConfirmScreen(), callback=_on_result)

    def action_help(self) -> None:
        self.notify(
            "q: quit  r: reset progress  motions logged by nvim plugin",
            title="vimaster help",
            timeout=5,
        )
