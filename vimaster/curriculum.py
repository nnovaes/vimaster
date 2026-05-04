from dataclasses import dataclass, field


@dataclass(frozen=True)
class Motion:
    name: str           # canonical id used in events.log, e.g. "dd", "ctrl-d"
    display: str        # shown in TUI, e.g. "dd", "^D", "f{char}"
    description: str
    category: str
    graduation_count: int = 15


ORDERED_MOTIONS: list[Motion] = [
    # Basic movement
    Motion("h",      "h",       "left one char",         "Basic"),
    Motion("l",      "l",       "right one char",        "Basic"),
    Motion("j",      "j",       "down one line",         "Basic"),
    Motion("k",      "k",       "up one line",           "Basic"),
    # Word movement
    Motion("w",      "w",       "next word start",       "Word"),
    Motion("b",      "b",       "prev word start",       "Word"),
    Motion("e",      "e",       "end of word",           "Word"),
    # Line movement
    Motion("0",      "0",       "start of line",         "Line"),
    Motion("$",      "$",       "end of line",           "Line"),
    # File movement
    Motion("gg",     "gg",      "top of file",           "File"),
    Motion("G",      "G",       "bottom of file",        "File"),
    # Editing
    Motion("dd",     "dd",      "delete line",           "Edit"),
    Motion("yy",     "yy",      "yank line",             "Edit"),
    Motion("p",      "p",       "paste after",           "Edit"),
    Motion("u",      "u",       "undo",                  "Edit"),
    Motion("dw",     "dw",      "delete word",           "Edit"),
    Motion("cw",     "cw",      "change word",           "Edit"),
    Motion("x",      "x",       "delete char",           "Edit"),
    # Insert
    Motion("o",      "o",       "open line below",       "Insert"),
    Motion("O",      "O",       "open line above",       "Insert"),
    Motion("A",      "A",       "append end of line",    "Insert"),
    # Search
    Motion("f",      "f{char}", "find char forward",     "Search"),
    Motion("/",      "/",       "search forward",        "Search"),
    Motion("n",      "n",       "next match",            "Search"),
    Motion("N",      "N",       "prev match",            "Search"),
    # Navigation
    Motion("%",      "%",       "jump to matching bracket", "Nav"),
    Motion("{",      "{",       "prev paragraph",        "Nav"),
    Motion("}",      "}",       "next paragraph",        "Nav"),
    Motion("ctrl-d", "^D",      "half page down",        "Nav"),
    Motion("ctrl-u", "^U",      "half page up",          "Nav"),
]

MOTION_BY_NAME: dict[str, Motion] = {m.name: m for m in ORDERED_MOTIONS}
