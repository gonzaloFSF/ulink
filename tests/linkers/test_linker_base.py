import threading
from unittest.mock import MagicMock, patch

import pytest

from ulink.utils.enums import LinkerStatus


def test_linker_flush_and_status():
    from ulink.linkers.linker import Linker

    class Dummy(Linker):
        def __init__(self):
            self.semaphore = threading.Semaphore(1)
            self.new_data_list = [1]
            self.actions = None
            self.execution_interval = 2
            self.step_count = 2
            self.service = MagicMock()
            self.linker_status = LinkerStatus.CLOSE.value

    d = Dummy()
    d.flush_data()
    assert d.new_data_list == []

    d.linker_status = LinkerStatus.OPEN.value
    d.start()
    assert d.linker_status == LinkerStatus.OPEN.value

    d.stop()
    assert d.linker_status == LinkerStatus.CLOSE.value


def test_check_new_data_collection():
    from ulink.linkers.linker import Linker

    class Dummy(Linker):
        def __init__(self, interval, step):
            self.semaphore = threading.Semaphore(1)
            self.new_data_list = []
            self.actions = {}
            self.execution_interval = interval
            self.step_count = step
            self.service = MagicMock()
            self.linker_status = LinkerStatus.OPEN.value

    assert Dummy(-1, 5).check_new_data_collection() is False
    assert Dummy(2, 4).check_new_data_collection() is True
    assert Dummy(3, 2).check_new_data_collection() is False


def test_set_new_action_releases_sem():
    from ulink.linkers.linker import Linker

    class Dummy(Linker):
        def __init__(self):
            self.semaphore = threading.Semaphore(0)
            self.new_data_list = []
            self.actions = {"a": 1}
            self.execution_interval = 1
            self.step_count = 1
            self.service = MagicMock()
            self.linker_status = LinkerStatus.OPEN.value

    with patch("ulink.linkers.linker.always_release_and_lock", lambda *a, **k: None):
        d = Dummy()
        d.set_new_action(MagicMock())
        d.service.set_actions.assert_called_once()


def test_check_linker_status_closed_raises():
    from ulink.linkers.linker import Linker
    from ulink.utils.exceptions import UnexpectedLinkerStatus

    class Dummy(Linker):
        def __init__(self):
            self.linker_status = LinkerStatus.CLOSE.value

    with pytest.raises(UnexpectedLinkerStatus):
        Dummy().check_linker_status()
