from __future__ import annotations

import argparse
import sys


def _run() -> None:
    from .app import VimasterApp
    app = VimasterApp()
    app.run()


def _stats() -> None:
    from rich.console import Console
    from rich.table import Table

    from .state import StateManager

    sm = StateManager()
    console = Console()
    table = Table(title="vimaster — all-time stats", show_lines=False)
    table.add_column("#", style="dim", width=4)
    table.add_column("Motion", style="bold yellow", width=8)
    table.add_column("Description", width=26)
    table.add_column("Category", style="italic dim", width=8)
    table.add_column("Presses", justify="right", width=8)
    table.add_column("Status", width=12)

    for row in sm.all_motion_stats():
        status = "[green]graduated[/]" if row["graduated"] else f"{row['press_count'] % 15}/15"
        table.add_row(
            str(row["rank"]),
            row["display"],
            row["description"],
            row["category"],
            str(row["press_count"]),
            status,
        )

    console.print(table)
    console.print(
        f"\n[dim]Graduated: {sm.total_graduated()}/30  "
        f"Sessions: {sm._state['total_sessions']}[/]"
    )


def _reset() -> None:
    from rich.console import Console
    from rich.prompt import Confirm

    from .state import StateManager

    console = Console()
    if Confirm.ask("[bold red]Reset all vimaster progress?[/] This cannot be undone"):
        StateManager().reset()
        console.print("[green]Progress reset.[/]")
    else:
        console.print("Aborted.")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="vimaster",
        description="vim motion trainer — tracks real usage via Neovim plugin",
    )
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("stats", help="print all-time motion stats")
    sub.add_parser("reset", help="reset all progress")

    args = parser.parse_args()

    if args.cmd == "stats":
        _stats()
    elif args.cmd == "reset":
        _reset()
    else:
        _run()


if __name__ == "__main__":
    main()
