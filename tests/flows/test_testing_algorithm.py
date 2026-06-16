import threading
from unittest.mock import MagicMock, patch

from ulink.utils.enums import LinkerStatus


def test_testing_algorithm_consumer_one_iteration(monkeypatch):
    import ulink.flows.testing_algorithm as ta

    monkeypatch.setattr(ta, "SEM", threading.Semaphore(1))

    linker = MagicMock()
    linker.linker_status = LinkerStatus.OPEN.value
    linker.new_data_list = [{"x": 1}]

    class _A:
        def __init__(self, config_path, **__):
            self.config_path = config_path

        def get_actions(self, records):
            return {"act": 1}

    def close_after_round(*_a, **_k):
        linker.linker_status = LinkerStatus.CLOSE.value

    with patch.object(ta, "always_release_and_lock", side_effect=close_after_round):
        ta.consumer(linker, [_A], config_path="cfg")

    linker.flush_data.assert_called_once()


@patch("ulink.flows.testing_algorithm.run_flow")
def test_testing_main(run_flow_mock):
    import ulink.flows.testing_algorithm as ta

    class _A:
        def __init__(self, *_, **__):
            pass

    ta.main(algorithm_classes=[_A], config_path="p")
    run_flow_mock.assert_called_once()
