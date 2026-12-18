from __future__ import annotations

import sys

if sys.platform == "win32":
    from totstats.shared.autostart_windows import LABEL_KEY, disable, enable, is_enabled
else:
    from totstats.shared.autostart_linux import LABEL_KEY, disable, enable, is_enabled

__all__ = ["LABEL_KEY", "disable", "enable", "is_enabled"]
