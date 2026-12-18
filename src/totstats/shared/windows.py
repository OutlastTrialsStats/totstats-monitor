from __future__ import annotations

import contextlib
import ctypes
from ctypes import wintypes
from pathlib import Path

SM_CXSMICON = 49
IMAGE_ICON = 1
LR_LOADFROMFILE = 0x10
PER_MONITOR_AWARE = 2
PER_MONITOR_AWARE_V2 = ctypes.c_void_p(-4)
SMALL_ICON = 16
# DWMWA_USE_IMMERSIVE_DARK_MODE, and its number on Windows 10 builds before 20H1.
DARK_MODE_ATTRIBUTES = (20, 19)
ASFW_ANY = -1
INFINITE = 0xFFFFFFFF

user32 = ctypes.WinDLL("user32", use_last_error=True)
user32.LoadImageW.restype = wintypes.HANDLE
user32.LoadImageW.argtypes = (
    wintypes.HINSTANCE,
    wintypes.LPCWSTR,
    wintypes.UINT,
    wintypes.INT,
    wintypes.INT,
    wintypes.UINT,
)
user32.GetSystemMetrics.restype = ctypes.c_int
user32.GetSystemMetrics.argtypes = (ctypes.c_int,)
user32.AllowSetForegroundWindow.restype = wintypes.BOOL
user32.AllowSetForegroundWindow.argtypes = (wintypes.DWORD,)

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
kernel32.CreateEventW.restype = wintypes.HANDLE
kernel32.CreateEventW.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR)
kernel32.SetEvent.restype = wintypes.BOOL
kernel32.SetEvent.argtypes = (wintypes.HANDLE,)
kernel32.WaitForMultipleObjects.restype = wintypes.DWORD
kernel32.WaitForMultipleObjects.argtypes = (
    wintypes.DWORD,
    ctypes.POINTER(wintypes.HANDLE),
    wintypes.BOOL,
    wintypes.DWORD,
)
kernel32.CloseHandle.restype = wintypes.BOOL
kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)


def enable_dpi_awareness() -> None:
    with contextlib.suppress(AttributeError):
        if user32.SetProcessDpiAwarenessContext(PER_MONITOR_AWARE_V2):
            return
    ctypes.WinDLL("shcore").SetProcessDpiAwareness(PER_MONITOR_AWARE)


def small_icon_size() -> int:
    return user32.GetSystemMetrics(SM_CXSMICON) or SMALL_ICON


def load_icon(path: Path, size: int) -> int | None:
    return user32.LoadImageW(None, str(path), IMAGE_ICON, size, size, LR_LOADFROMFILE) or None


def set_dark_title_bar(widget_id: int, dark: bool) -> None:
    # Tk hands out the id of its client area; the title bar belongs to the frame around it.
    user32.GetParent.restype = wintypes.HWND
    user32.GetParent.argtypes = (wintypes.HWND,)
    hwnd = user32.GetParent(widget_id) or widget_id
    dwmapi = ctypes.WinDLL("dwmapi")
    dwmapi.DwmSetWindowAttribute.restype = ctypes.c_long
    dwmapi.DwmSetWindowAttribute.argtypes = (wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD)
    value = ctypes.c_int(1 if dark else 0)
    for attribute in DARK_MODE_ATTRIBUTES:
        if dwmapi.DwmSetWindowAttribute(hwnd, attribute, ctypes.byref(value), ctypes.sizeof(value)) == 0:
            return


def allow_set_foreground_window() -> None:
    user32.AllowSetForegroundWindow(wintypes.DWORD(ASFW_ANY & 0xFFFFFFFF))


def create_event(name: str | None, manual_reset: bool = False) -> tuple[int | None, int]:
    handle = kernel32.CreateEventW(None, manual_reset, False, name)
    return handle or None, ctypes.get_last_error()


def set_event(handle: int) -> bool:
    return bool(kernel32.SetEvent(handle))


def close_handle(handle: int) -> None:
    kernel32.CloseHandle(handle)


def wait_any(handles: tuple[int, ...]) -> int:
    array = (wintypes.HANDLE * len(handles))(*handles)
    return kernel32.WaitForMultipleObjects(len(handles), array, False, INFINITE)
