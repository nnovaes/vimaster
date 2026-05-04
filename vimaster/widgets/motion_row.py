from textual.app import ComposeResult
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Label, ProgressBar

from ..curriculum import Motion


class MotionRow(Widget):
    """One row in the motion list: rank · key · description · progress bar."""

    DEFAULT_CSS = """
    MotionRow {
        height: 3;
        layout: horizontal;
        align: left middle;
        padding: 0 1;
    }
    MotionRow .rank {
        width: 4;
        color: $text-muted;
    }
    MotionRow .key {
        width: 10;
        text-style: bold;
        color: $warning;
    }
    MotionRow .desc {
        width: 28;
        color: $text;
    }
    MotionRow .category {
        width: 8;
        color: $text-muted;
        text-style: italic;
    }
    MotionRow ProgressBar {
        width: 20;
    }
    MotionRow ProgressBar > .bar--bar {
        color: $success;
    }
    MotionRow.graduated {
        color: $success-muted;
        text-style: dim;
    }
    MotionRow.flash .key {
        color: $success;
        text-style: bold reverse;
    }
    """

    count: reactive[int] = reactive(0)

    def __init__(self, rank: int, motion: Motion, initial_count: int = 0) -> None:
        super().__init__()
        self._rank = rank
        self._motion = motion
        self.count = initial_count

    def compose(self) -> ComposeResult:
        yield Label(f"{self._rank:>2}.", classes="rank")
        yield Label(self._motion.display, classes="key")
        yield Label(self._motion.description, classes="desc")
        yield Label(self._motion.category, classes="category")
        yield ProgressBar(
            total=self._motion.graduation_count,
            show_eta=False,
            show_percentage=False,
        )

    def on_mount(self) -> None:
        self.query_one(ProgressBar).advance(self.count)

    def watch_count(self, new_count: int) -> None:
        try:
            bar = self.query_one(ProgressBar)
        except Exception:
            return
        bar.update(progress=new_count)

    def flash(self) -> None:
        """Briefly highlight the key label to show a detection."""
        self.add_class("flash")
        self.set_timer(0.3, lambda: self.remove_class("flash"))

    def graduate(self) -> None:
        self.add_class("graduated")
