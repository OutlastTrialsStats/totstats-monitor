from __future__ import annotations

import contextlib
import time
import tkinter as tk
from collections.abc import Callable
from dataclasses import fields, replace
from tkinter import ttk
from typing import TYPE_CHECKING

from PIL import Image, ImageTk

from totstats.presence.catalog import Catalog, TrialInfo
from totstats.presence.render import PLACEHOLDERS, render
from totstats.presence.state import Activity, GameState, InvasionRole
from totstats.shared.i18n import Translator
from totstats.shared.settings import PresenceOptions, clean_template
from totstats.ui import graphics, theme, widgets
from totstats.ui.discord_card import CardText, DiscordCard

if TYPE_CHECKING:
    from totstats.app import App

SAMPLE_CATALOG = Catalog(
    trials={
        "FP_Trial": TrialInfo("Grind the Bad Apples", "photo_FP_Trial", "Fun Park"),
        "CHA_MT01": TrialInfo("Escape the Courthouse", "photo_CHA_MT01", "Courthouse"),
        "PSA_MT01": TrialInfo("Teach the Police Officer", "photo_PSA_MT01", "Police Station"),
    }
)

EXAMPLES = (
    (
        "customize.example_trial",
        GameState(
            activity=Activity.TRIAL,
            program_id="programCoreFP",
            trial_id="FP_Trial",
            difficulty=2,
            party_size=3,
            trial_started_at=1.0,
        ),
    ),
    (
        "customize.example_escalation",
        GameState(
            activity=Activity.CHAIN,
            program_id="programCHAIN",
            trial_id="CHA_MT01",
            difficulty=4,
            chain_step=3,
            party_size=2,
            trial_started_at=1.0,
        ),
    ),
    (
        "customize.example_invasion",
        GameState(
            activity=Activity.TRIAL,
            program_id="programINVASION",
            trial_id="PSA_MT01",
            difficulty=3,
            invasion_role=InvasionRole.IMPOSTER,
            trial_started_at=1.0,
        ),
    ),
    ("customize.example_sleep_room", GameState(activity=Activity.SLEEP_ROOM, party_size=2)),
)

PREVIEW_ELAPSED = 754
TOGGLES = tuple(item.name for item in fields(PresenceOptions) if item.name.startswith("show_"))
PREVIEW_PROFILE = "preview"
# Sizes in pixels at 100 % display scale.
ICON = 18
WRAP = 360


class PresencePage:
    def __init__(
        self, parent: ttk.Frame, app: App, palette: theme.Palette, on_done: Callable[[], None]
    ) -> None:
        self._parent = parent
        self._app = app
        self._on_done = on_done
        self._tr = tr = app.tr
        self._images: list[ImageTk.PhotoImage] = []
        self._details = tk.StringVar(master=parent)
        self._state = tk.StringVar(master=parent)
        self._example = tk.StringVar(master=parent, value=EXAMPLES[0][0])
        self._toggles = {name: tk.BooleanVar(master=parent) for name in TOGGLES}
        app.artwork.retry_failed()

        ttk.Label(parent, text=tr.t("customize.subtitle"), style="Muted.TLabel").pack(
            anchor="w", padx=20, pady=(12, 0)
        )
        body = ttk.Frame(parent, padding=(20, 8, 20, 16))
        body.pack(fill=tk.BOTH, expand=True)
        body.columnconfigure(0, weight=1, uniform="column")
        body.columnconfigure(1, weight=1, uniform="column")
        left = ttk.Frame(body)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        right = ttk.Frame(body)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        self._build_toggles(left, tr, palette)
        self._build_preview(right, tr, palette)
        self._build_texts(right, tr, palette)
        self._build_footer(parent, tr, palette)

        self._load(app.settings.presence)
        for var in (*self._toggles.values(), self._details, self._state, self._example):
            var.trace_add("write", self._on_change)
        self._update_preview()

    def _px(self, value: float) -> int:
        return widgets.px(self._parent, value)

    def _image(self, picture: Image.Image) -> ImageTk.PhotoImage:
        photo = ImageTk.PhotoImage(picture, master=self._parent)
        self._images.append(photo)
        return photo

    def _build_toggles(self, parent: ttk.Frame, tr: Translator, palette: theme.Palette) -> None:
        ttk.Label(parent, text=tr.t("customize.show"), style="Section.TLabel").pack(anchor="w", pady=(0, 6))
        rows = [
            widgets.SwitchRow(
                tr.t(f"customize.{name}"),
                var,
                self._image(graphics.icon(name, self._px(ICON), palette.muted)),
            )
            for name, var in self._toggles.items()
        ]
        widgets.switch_card(parent, palette, rows)

    def _build_preview(self, parent: ttk.Frame, tr: Translator, palette: theme.Palette) -> None:
        heading = ttk.Frame(parent)
        heading.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(heading, text=tr.t("customize.preview"), style="Section.TLabel").pack(side=tk.LEFT)
        examples = ttk.Frame(heading)
        examples.pack(side=tk.RIGHT)
        for key, _sample in EXAMPLES:
            ttk.Radiobutton(
                examples, text=tr.t(key), value=key, variable=self._example, style="Toggle.TButton"
            ).pack(side=tk.LEFT, padx=(2, 0))

        text = CardText(
            tr.t("customize.card_you"), tr.t("customize.card_online"), tr.t("customize.card_playing")
        )
        self._card = DiscordCard(parent, palette, self._app.artwork, widgets.logo(), text)
        self._card.canvas.pack(anchor="w")

    def _build_texts(self, parent: ttk.Frame, tr: Translator, palette: theme.Palette) -> None:
        ttk.Label(parent, text=tr.t("customize.texts"), style="Section.TLabel").pack(anchor="w", pady=(16, 6))
        card = ttk.Frame(parent, style="Card.TFrame", padding=(14, 10))
        card.pack(fill=tk.X)
        card.columnconfigure(1, weight=1)
        entries = []
        inputs = (("customize.details", self._details), ("customize.state", self._state))
        for row, (key, var) in enumerate(inputs):
            label = ttk.Label(card, text=tr.t(key), style="Card.TLabel")
            label.grid(row=row, column=0, sticky="w", padx=(0, 10), pady=3)
            entry = ttk.Entry(card, textvariable=var, style="Card.TEntry")
            entry.grid(row=row, column=1, sticky="ew", pady=3)
            entry.bind("<FocusIn>", lambda _event, target=entry: self._set_target(target))
            entries.append(entry)
        self._target = entries[0]

        # Wrapped by hand into two rows: Tk has no flowing layout.
        per_row = (len(PLACEHOLDERS) + 1) // 2
        for start in range(0, len(PLACEHOLDERS), per_row):
            chips = tk.Frame(card, bg=palette.surface)
            gap = 6 if start else 10
            chips.grid(row=2 + start // per_row, column=0, columnspan=2, sticky="w", pady=(gap, 0))
            for name in PLACEHOLDERS[start:start + per_row]:
                ttk.Button(
                    chips, text=f"{{{name}}}", style="Placeholder.TButton", takefocus=False,
                    command=lambda placeholder=name: self._insert(placeholder),
                ).pack(side=tk.LEFT, padx=(0, 6))

        ttk.Label(
            card, text=tr.t("customize.placeholders_hint"), style="Hint.Card.TLabel",
            wraplength=self._px(WRAP), justify=tk.LEFT,
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(8, 0))

    def _build_footer(self, parent: ttk.Frame, tr: Translator, palette: theme.Palette) -> None:
        footer = widgets.footer(parent, palette)
        reset = self._image(graphics.icon("reset", self._px(14), palette.muted))
        ttk.Button(footer, text=tr.t("customize.reset"), image=reset, compound=tk.LEFT,
                   command=self._reset).pack(side=tk.LEFT)
        ttk.Button(footer, text=tr.t("customize.save"), style="Accent.TButton", width=12,
                   command=self._save).pack(side=tk.RIGHT)
        ttk.Button(footer, text=tr.t("customize.cancel"), width=12,
                   command=self._on_done).pack(side=tk.RIGHT, padx=(0, 8))

    def _set_target(self, entry: ttk.Entry) -> None:
        self._target = entry

    def _insert(self, name: str) -> None:
        entry = self._target
        if entry is None:
            return
        with contextlib.suppress(tk.TclError):
            # Like typing: a selection is replaced, not pushed aside.
            if entry.selection_present():
                entry.delete(tk.SEL_FIRST, tk.SEL_LAST)
            entry.insert(tk.INSERT, f"{{{name}}}")
            entry.focus_set()

    def _load(self, options: PresenceOptions) -> None:
        for name, var in self._toggles.items():
            var.set(getattr(options, name))
        self._details.set(options.details_template)
        self._state.set(options.state_template)

    def _options(self) -> PresenceOptions:
        return PresenceOptions(
            **{name: var.get() for name, var in self._toggles.items()},
            details_template=clean_template(self._details.get()),
            state_template=clean_template(self._state.get()),
        )

    def _on_change(self, *_args: object) -> None:
        with contextlib.suppress(tk.TclError):
            self._update_preview()

    def _update_preview(self) -> None:
        samples = dict(EXAMPLES)
        state = samples.get(self._example.get(), EXAMPLES[0][1])
        now = time.time()
        if state.trial_started_at:
            state = replace(state, trial_started_at=now - PREVIEW_ELAPSED)
        payload = render(
            state, SAMPLE_CATALOG, PREVIEW_PROFILE, now - PREVIEW_ELAPSED, self._options(), self._tr
        )
        self._card.show(payload, now)

    def _reset(self) -> None:
        self._load(PresenceOptions())

    def _save(self) -> None:
        options = self._options()
        self._on_done()
        self._app.apply_presence_options(options)
