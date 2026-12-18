from __future__ import annotations

import os
import socket
import sys
import threading
from collections.abc import Callable

from totstats import APP_NAME
from totstats.shared import paths

EVENT_NAME = f"Local\\{APP_NAME}-show"
ERROR_ACCESS_DENIED = 5
ERROR_ALREADY_EXISTS = 183
LOCK_FILE = "instance.lock"
SOCKET_FILE = "instance.sock"
SHOW_MESSAGE = b"show"
TIMEOUT = 2.0


class _Listener:
    _listener: threading.Thread | None = None

    def listen(self, on_show: Callable[[], None]) -> None:
        self._listener = threading.Thread(target=self._serve, args=(on_show,), name="instance", daemon=True)
        self._listener.start()

    def release(self) -> None:
        self._wake()
        listener, self._listener = self._listener, None
        if listener is not None:
            listener.join(TIMEOUT)
        self._close()


if sys.platform == "win32":
    from totstats.shared import windows

    class SingleInstance(_Listener):
        def __init__(self) -> None:
            self._event: int | None = None
            self._stop, _ = windows.create_event(None, manual_reset=True)

        def acquire(self) -> bool:
            self._event, error = windows.create_event(EVENT_NAME)
            if self._event is None:
                return error != ERROR_ACCESS_DENIED
            return error != ERROR_ALREADY_EXISTS

        def notify_running(self) -> bool:
            if self._event is None:
                return False
            windows.allow_set_foreground_window()
            return windows.set_event(self._event)

        def _serve(self, on_show: Callable[[], None]) -> None:
            if self._event is None or self._stop is None:
                return
            while windows.wait_any((self._event, self._stop)) == 0:
                on_show()

        def _wake(self) -> None:
            if self._stop is not None:
                windows.set_event(self._stop)

        def _close(self) -> None:
            for handle in (self._event, self._stop):
                if handle is not None:
                    windows.close_handle(handle)
            self._event = self._stop = None

else:
    import errno
    import fcntl

    class SingleInstance(_Listener):
        def __init__(self) -> None:
            self._lock: int | None = None
            self._server: socket.socket | None = None

        def acquire(self) -> bool:
            folder = paths.data_dir()
            try:
                folder.mkdir(parents=True, exist_ok=True)
                lock = os.open(folder / LOCK_FILE, os.O_RDWR | os.O_CREAT, 0o600)
            except OSError:
                return True
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                os.close(lock)
                return exc.errno not in (errno.EWOULDBLOCK, errno.EAGAIN)
            self._lock = lock
            path = folder / SOCKET_FILE
            server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                path.unlink(missing_ok=True)
                server.bind(str(path))
                server.listen(4)
                self._server = server
            except OSError:
                server.close()
            return True

        def notify_running(self) -> bool:
            try:
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
                    client.settimeout(TIMEOUT)
                    client.connect(str(paths.data_dir() / SOCKET_FILE))
                    client.sendall(SHOW_MESSAGE)
                return True
            except OSError:
                return False

        def _serve(self, on_show: Callable[[], None]) -> None:
            server = self._server
            if server is None:
                return
            while True:
                try:
                    connection, _ = server.accept()
                except OSError:
                    return
                with connection:
                    connection.settimeout(TIMEOUT)
                    try:
                        if connection.recv(len(SHOW_MESSAGE)) == SHOW_MESSAGE:
                            on_show()
                    except OSError:
                        pass

        def _wake(self) -> None:
            if self._server is not None:
                try:
                    self._server.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

        def _close(self) -> None:
            if self._server is not None:
                self._server.close()
                self._server = None
            if self._lock is not None:
                os.close(self._lock)
                self._lock = None
