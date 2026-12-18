from __future__ import annotations

import threading
from unittest.mock import Mock

import pytest

from totstats import __main__ as entry
from totstats.shared import paths, single_instance
from totstats.shared.single_instance import SingleInstance


@pytest.fixture
def make(monkeypatch, request, tmp_path):
    monkeypatch.setattr(single_instance, "EVENT_NAME", f"Local\\totstats-test-{request.node.name}")
    monkeypatch.setattr(paths, "data_dir", lambda: tmp_path)
    made = []

    def factory() -> SingleInstance:
        made.append(SingleInstance())
        return made[-1]

    yield factory
    for instance in made:
        instance.release()


def test_only_the_first_instance_acquires(make):
    assert make().acquire()
    assert not make().acquire()


def test_a_released_instance_frees_the_lock(make):
    first = make()
    assert first.acquire()
    first.release()
    assert make().acquire()


@pytest.mark.parametrize("listen_first", [True, False], ids=["listening", "not-yet-listening"])
def test_a_second_start_asks_the_first_to_show(make, listen_first):
    first, second = make(), make()
    shown = threading.Event()
    assert first.acquire()
    if listen_first:
        first.listen(shown.set)

    assert not second.acquire()
    assert second.notify_running()
    if not listen_first:
        first.listen(shown.set)
    assert shown.wait(5)


def test_release_stops_the_listener(make):
    first = make()
    assert first.acquire()
    first.listen(lambda: None)
    listener = first._listener

    first.release()
    assert not listener.is_alive()


@pytest.mark.parametrize(("argv", "notified"), [([], True), (["--silent"], False)])
def test_a_second_start_exits_and_only_a_start_by_hand_asks_for_the_window(monkeypatch, argv, notified):
    busy = Mock(**{"acquire.return_value": False})
    monkeypatch.setattr(single_instance, "SingleInstance", lambda: busy)

    assert entry.main(argv) == 0
    assert busy.notify_running.called is notified
