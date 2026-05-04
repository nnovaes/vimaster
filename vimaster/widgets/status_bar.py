from textual.app import ComposeResult
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Label


class StatusBar(Widget):
    """Bottom status line: last detected motion · session presses · graduated count."""

    DEFAULT_CSS = """
    StatusBar {
        height: 1;
        layout: horizontal;
        background: $panel;
        padding: 0 1;
        dock: bottom;
    }
    StatusBar Label {
        color: $text-muted;
    }
    StatusBar .last {
        width: 1fr;
    }
    StatusBar .session {
        width: 1fr;
        text-align: center;
    }
    StatusBar .graduated {
        width: 1fr;
        text-align: right;
    }
    """

    last_motion: reactive[str] = reactive("—")
    session_count: reactive[int] = reactive(0)
    graduated_count: reactive[int] = reactive(0)
    total_motions: int = 30

    def compose(self) -> ComposeResult:
        yield Label("", classes="last")
        yield Label("", classes="session")
        yield Label("", classes="graduated")

    def watch_last_motion(self, value: str) -> None:
        self.query_one(".last", Label).update(f"Last: {value}")

    def watch_session_count(self, value: int) -> None:
        self.query_one(".session", Label).update(f"Session: {value} presses")

    def watch_graduated_count(self, value: int) -> None:
        self.query_one(".graduated", Label).update(
            f"Graduated: {value}/{self.total_motions}"
        )
