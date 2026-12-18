from __future__ import annotations

import contextlib
import tkinter as tk
from collections.abc import Callable
from tkinter import ttk
from typing import TYPE_CHECKING

from PIL import ImageTk

from totstats import APP_NAME
from totstats.shared.i18n import AUTO
from totstats.ui import graphics, theme, widgets, window_icon
from totstats.ui.presence_page import PresencePage

if TYPE_CHECKING:
    from totstats.app import App

GENERAL = "general"
PRESENCE = "presence"
TABS = (GENERAL, PRESENCE)
LOGO = 40


class MainWindow:
    def __init__(self, root: tk.Tk, app: App) -> None:
        self._root = root
        self._app = app
        self._window: tk.Toplevel | None = None
        self._notebook: ttk.Notebook | None = None
        self._status: ttk.Label | None = None
        self._switches: list[tuple[tk.BooleanVar, Callable[[], bool]]] = []
        self._logo: ImageTk.PhotoImage | None = None

    def open(self, tab: str = GENERAL) -> None:
        if self._window is not None:
            try:
                self._notebook.select(TABS.index(tab))
                self._window.deiconify()
                self._window.lift()
                self._window.focus_force()
                return
            except tk.TclError:
                self._window = None
        try:
            self._build(tab)
        except tk.TclError:
            self.close()
        except Exception:
            self.close()
            raise

    def close(self) -> None:
        window, self._window = self._window, None
        self._notebook = None
        self._status = None
        self._switches = []
        self._logo = None
        if window is not None:
            with contextlib.suppress(tk.TclError):
                window.destroy()

    def rebuild(self) -> None:
        if self._window is None:
            return
        tab = TABS[self._notebook.index("current")]
        self.close()
        self.open(tab)

    def refresh(self) -> None:
        if self._window is None:
            return
        with contextlib.suppress(tk.TclError):
            self._status.configure(text=self._app.tr.t("tray.status", status=self._app.status_text()))
            for var, is_on in self._switches:
                var.set(is_on())

    def _build(self, tab: str) -> None:
        tr = self._app.tr
        palette = theme.apply(self._root)
        window = tk.Toplevel(self._root)
        window.withdraw()
        self._window = window
        window.title(APP_NAME)
        window.protocol("WM_DELETE_WINDOW", self.close)
        window.resizable(False, False)
        window_icon.apply(window)

        outer = ttk.Frame(window)
        outer.pack(fill=tk.BOTH, expand=True)
        self._build_header(outer)

        notebook = ttk.Notebook(outer)
        notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=(10, 12))
        self._notebook = notebook
        general = ttk.Frame(notebook)
        presence = ttk.Frame(notebook)
        notebook.add(general, text=tr.t("window.tab_general"))
        notebook.add(presence, text=tr.t("window.tab_presence"))
        self._build_general(general, palette)
        PresencePage(presence, self._app, palette, self.close)
        notebook.select(TABS.index(tab))
        self.refresh()

        window.bind("<Escape>", lambda _event: self.close())
        theme.title_bar(window, palette)
        window.deiconify()
        window.focus_force()

    def _build_header(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent, padding=(20, 16, 20, 0))
        header.pack(fill=tk.X)
        picture = graphics.fit(widgets.logo(), widgets.px(self._root, LOGO))
        self._logo = ImageTk.PhotoImage(picture, master=self._window)
        ttk.Label(header, image=self._logo).pack(side=tk.LEFT, padx=(0, 12))
        titles = ttk.Frame(header)
        titles.pack(side=tk.LEFT, fill=tk.X)
        ttk.Label(titles, text=APP_NAME, style="Title.TLabel").pack(anchor="w")
        self._status = ttk.Label(titles, style="Muted.TLabel")
        self._status.pack(anchor="w")

    def _build_general(self, parent: ttk.Frame, palette: theme.Palette) -> None:
        app, tr = self._app, self._app.tr
        body = ttk.Frame(parent, padding=(20, 12, 20, 16))
        body.pack(fill=tk.BOTH, expand=True)

        ttk.Label(body, text=tr.t("general.features"), style="Section.TLabel").pack(anchor="w", pady=(0, 6))
        rows = []
        for key, is_on, toggle in app.switches():
            var = tk.BooleanVar(master=parent, value=is_on())
            self._switches.append((var, is_on))
            rows.append(widgets.SwitchRow(tr.t(key), var, command=toggle))
        widgets.switch_card(body, palette, rows)

        ttk.Label(body, text=tr.t("general.app"), style="Section.TLabel").pack(anchor="w", pady=(16, 6))
        card = widgets.card(body)
        card.columnconfigure(0, weight=1)
        ttk.Label(card, text=tr.t("tray.language"), style="Card.TLabel").grid(
            row=0, column=0, sticky="w", padx=(8, 12), pady=10
        )
        available = app.locales.available()
        codes = [AUTO, *available]
        language = ttk.Combobox(
            card, values=[tr.t("tray.language_auto"), *available.values()], state="readonly", width=18
        )
        language.current(codes.index(app.language_in_use()))
        language.grid(row=0, column=1, sticky="e", padx=(8, 4), pady=6)
        language.bind(
            "<<ComboboxSelected>>",
            lambda _event: app.ui.post(lambda code=codes[language.current()]: app.set_language(code)),
        )

        footer = widgets.footer(parent, palette)
        ttk.Button(footer, text=tr.t("tray.console"), command=app.open_console).pack(side=tk.LEFT)
        ttk.Button(footer, text=tr.t("tray.uninstall"), command=app.uninstall).pack(side=tk.LEFT, padx=(8, 0))
        ttk.Button(footer, text=tr.t("tray.exit"), width=12, command=app.quit).pack(side=tk.RIGHT)
