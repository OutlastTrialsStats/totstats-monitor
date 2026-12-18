from __future__ import annotations

import functools
import tkinter as tk
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from tkinter import ttk

from PIL import Image, ImageTk

from totstats.shared import paths
from totstats.ui import theme


@dataclass(frozen=True)
class SwitchRow:
    text: str
    var: tk.BooleanVar
    icon: ImageTk.PhotoImage | None = None
    command: Callable[[], None] | None = None


def px(widget: tk.Misc, value: float) -> int:
    return round(value * widget.winfo_fpixels("1i") / 96.0)


@functools.cache
def logo() -> Image.Image:
    try:
        with Image.open(paths.logo_path()) as image:
            return image.convert("RGBA")
    except OSError:
        return Image.new("RGBA", (1, 1), (0, 0, 0, 0))


def card(parent: tk.Misc, padding: tuple[int, int] = (6, 4)) -> ttk.Frame:
    frame = ttk.Frame(parent, style="Card.TFrame", padding=padding)
    frame.pack(fill=tk.X)
    return frame


def switch_card(parent: tk.Misc, palette: theme.Palette, rows: Sequence[SwitchRow]) -> ttk.Frame:
    frame = card(parent)
    frame.columnconfigure(1, weight=1)
    for index, row in enumerate(rows):
        line = index * 2
        if index:
            tk.Frame(frame, height=1, bg=palette.line).grid(row=line - 1, column=0, columnspan=3, sticky="ew")
        labels = []
        if row.icon is not None:
            icon = ttk.Label(frame, image=row.icon, style="Card.TLabel")
            icon.grid(row=line, column=0, padx=(8, 12), pady=10)
            labels.append(icon)
        text = ttk.Label(frame, text=row.text, style="Card.TLabel")
        text.grid(row=line, column=1, sticky="w", padx=(0, 0) if row.icon is not None else (8, 0), pady=10)
        labels.append(text)
        switch = ttk.Checkbutton(
            frame, variable=row.var, style="Card.Switch.TCheckbutton", command=row.command
        )
        switch.grid(row=line, column=2, padx=(8, 4))
        for label in labels:
            label.bind("<Button-1>", lambda _event, button=switch: button.invoke())
    return frame


def footer(parent: tk.Misc, palette: theme.Palette) -> ttk.Frame:
    tk.Frame(parent, height=1, bg=palette.line).pack(fill=tk.X)
    frame = ttk.Frame(parent, padding=(20, 12))
    frame.pack(fill=tk.X)
    return frame
