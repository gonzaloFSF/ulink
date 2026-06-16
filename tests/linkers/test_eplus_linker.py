import threading
from unittest.mock import MagicMock, patch

from ulink.utils.enums import LinkerStatus


def _linker_kwargs():
    return {
        "weather_file": "w.epw",
        "idf_file": "f.idf",
        "required_inputs": [],
        "required_variables": [],
        "required_outputs": [],
    }


@patch("ulink.linkers.eplus.EplusService")
def test_eplus_step_callback_collects_and_updates(EplusService):
    from ulink.linkers.eplus import EplusLink

    svc = MagicMock()
    svc.get_new_entry = MagicMock(return_value={"k": 1})
    EplusService.return_value = svc

    sem = threading.Semaphore(0)
    linker = EplusLink(sem, -1, **_linker_kwargs())
    state = object()
    linker._EplusLink__step_call_back(state)

    assert len(linker.new_data_list) == 1
    svc.get_new_entry.assert_called_once_with(state)


@patch("ulink.linkers.eplus.EplusService")
def test_eplus_start_callback_loads_handlers(EplusService):
    from ulink.linkers.eplus import EplusLink

    svc = MagicMock()
    EplusService.return_value = svc
    linker = EplusLink(threading.Semaphore(0), -1, **_linker_kwargs())
    linker._EplusLink__start_call_back({"s": 1})
    svc.load_handlers.assert_called_once_with({"s": 1})


@patch("ulink.linkers.linker.always_release_and_lock", lambda *a, **k: None)
@patch("ulink.linkers.eplus.EplusService")
def test_eplus_step_applies_actions_when_interval_matches(EplusService):
    from ulink.linkers.eplus import EplusLink

    svc = MagicMock()
    svc.get_new_entry = MagicMock(return_value={"k": 1})
    EplusService.return_value = svc

    linker = EplusLink(threading.Semaphore(0), 1, **_linker_kwargs())
    linker.linker_status = LinkerStatus.OPEN.value
    linker.actions = {"act": 1}
    linker._EplusLink__step_call_back(object())
    svc.set_actions.assert_called_once()


@patch("ulink.linkers.eplus.EplusService")
def test_eplus_end_callback_stops(EplusService):
    from ulink.linkers.eplus import EplusLink

    svc = MagicMock()
    EplusService.return_value = svc
    linker = EplusLink(threading.Semaphore(0), -1, **_linker_kwargs())
    linker._EplusLink__end_call_back()
    assert linker.linker_status == LinkerStatus.CLOSE.value
