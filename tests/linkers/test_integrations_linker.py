import importlib
import threading
from unittest.mock import MagicMock, patch


def _svc_kwargs():
    return {
        "required_inputs": [],
        "required_variables": [],
        "required_outputs": [],
    }


@patch("ulink.linkers.integrations.time.sleep", lambda *a, **k: None)
@patch("ulink.linkers.integrations.IntegrationsService")
def test_integrations_link_runs_steps(IntegrationsService):
    inst = MagicMock()
    inst.get_new_entry = MagicMock(return_value={"t": 1})
    IntegrationsService.return_value = inst

    mod = importlib.import_module("ulink.linkers.integrations")
    sem = threading.Semaphore(1)
    # execution_interval=-1 avoids set_new_action / always_release_and_lock busy-wait
    linker = mod.IntegrationsLink(sem, total_steps=2, execution_interval=-1, **_svc_kwargs())
    linker.start()

    assert linker.step_count == 2
    assert inst.get_new_entry.call_count == 2
