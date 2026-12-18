# Contributing

Thanks for helping out. This is a small app for Windows and Linux; the setup is correspondingly small.

## Development setup

```powershell
py -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
```

`requirements-dev.txt` installs the project itself in editable mode, which is what puts the
`src/` layout on the import path. Without it `python -m totstats` finds nothing.

## Running it without the game

Starting the app for real sends data to the live API.
Use `--dry-run` instead:

```powershell
# Copy a session's logs somewhere safe first; the game overwrites OPP.log.
New-Item -ItemType Directory -Force C:\temp\logs | Out-Null
Copy-Item "$env:LOCALAPPDATA\OPP\Saved\Logs\*.log" C:\temp\logs

.venv\Scripts\python -m totstats --dry-run --verbose --logs-dir C:\temp\logs
```

A dry run reads the given directory whether or not the game is running, keeps its settings in
memory and touches neither the registry nor the autostart entry. It replays the whole file on
startup, so a recorded session runs end to end.

| Flag | Effect |
|---|---|
| `--dry-run` | Read logs without the game, send nothing, touch nothing |
| `--logs-dir PATH` | Read from PATH instead of the game's own log folder (`%LOCALAPPDATA%\OPP\Saved\Logs` on Windows, the Steam Proton prefix on Linux) |
| `--presence-connect` | Talk to Discord for real during a dry run, instead of only logging the status |
| `--verbose` | Log at debug level, including replayed lines |
| `--silent` | No console output; this is what the autostart entry uses |

## Before opening a pull request

```powershell
.venv\Scripts\ruff check .
```

CI runs the same command and the build job depends on it.

To produce the release files:

```powershell
.venv\Scripts\python build.py
```

On Windows this builds the program folder in `dist/TOTStatsMonitor` and, if
[Inno Setup 6](https://jrsoftware.org/isinfo.php) is installed, the installer
`dist/TOTStatsMonitor-Setup.exe` from `installer/TOTStatsMonitor.iss`. On Linux it builds the single
file `dist/TOTStatsMonitor-linux-x86_64`.

`build.py` refuses to build if the version in `src/totstats/__init__.py` disagrees with
`.release-please-manifest.json`. Both are updated by `release-please`; do not bump either by hand.

## Code layout

```
src/totstats/
├─ __main__.py    argparse CLI
├─ app.py         wiring and lifecycle — the only place that knows every component
├─ shared/        infrastructure both features need
├─ contribute/    the contribute feature
├─ presence/      the Discord Rich Presence feature
└─ ui/            tray icon and console window
```

The rule that keeps this workable: **`shared/` knows nothing about features, and features know
nothing about each other.** Anything Discord-specific goes in `presence/`, not in `shared/` and
never in `contribute/`.

`shared/log_tail.py` is the piece to understand first. The game's log is read once, by one
tailer, and dispatched to subscribers — reading it twice would double the I/O and let two
features disagree about what the game is doing. A feature subscribes with a list of literal
substrings it cares about, and only lines containing one of them reach it.

A feature is a package under `src/totstats/` with a service class exposing `INTERESTS`,
`on_line(line)` and `on_rotate()`; `app.py` subscribes it to the tailer. Sinks run on the watcher
thread and must not block — enqueue and return.

## Adding a translation

Copy `locales/en.json` to `locales/<code>.json`, where `<code>` is the two-letter language code
(`it`, `pl`, …, or `pt-BR` for a regional variant), set `_meta.name` to the language's own name and
translate the values. English is the reference: every key in `en.json` must also be in your file.

- Leave the keys alone and keep placeholders such as `{status}` or `{step}` exactly as they are.
- Leave **Discord Rich Presence** and **TOTStatsMonitor** untranslated.
- For game terms (Sleep Room, Trial, Escalation, …) use the words the game itself uses in that
  language.

`tests/test_i18n.py` checks that every file has the same keys and placeholders as `en.json`. To try
a translation without building, start the app from source and pick it under **Language** in the
tray menu. The new language appears there automatically.

## Logo and banner

The source files are the SVGs in `doc/branding/`. Everything the app, the installer and the README
use is rendered from them: run `python tools/make_assets.py` after changing one. It needs a Chrome,
Chromium or Edge installation to render the SVGs and writes `assets/icon.ico`, `assets/logo.png`,
the setup wizard images in `installer/img/`, `doc/banner.png` and `doc/social-preview.png`. The last one is the
GitHub social preview and is uploaded by hand under the repository settings.

## Commit messages

[Conventional Commits](https://www.conventionalcommits.org/), described in
[doc/commit-convention.md](commit-convention.md). They drive the version bump and the
changelog, so the type you pick has consequences.
