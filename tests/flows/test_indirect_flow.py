from unittest.mock import MagicMock, patch

import pytest


def _linker_open(**attrs):
    lk = MagicMock()
    lk.linker_status = "OPEN"
    for k, v in attrs.items():
        setattr(lk, k, v)
    return lk


@patch("ulink.flows.indirect_testing_algorithm.run_flow")
def test_indirect_main_wires_run_flow(run_flow_mock):
    import ulink.flows.indirect_testing_algorithm as ind

    class _A:
        def __init__(self, *a, **k):
            pass

        def run(self):
            pass

    ind.main(algorithm_class=_A, config_path="p")
    run_flow_mock.assert_called_once()
    assert run_flow_mock.call_args[1]["flow_type"] == "INDIRECT_TESTING_ALGORITHM"
    consumer = run_flow_mock.call_args[1]["consumer"]
    assert consumer is not None


def test_send_actions_sets_linker_actions():
    import ulink.flows.indirect_testing_algorithm as ind

    lk = _linker_open()
    with patch.object(ind, "always_release_and_lock"):
        ind.send_actions(lk, {"setpoint": 21.5})
    assert lk.actions == {"setpoint": 21.5}


def test_send_actions_raises_when_linker_closed():
    import ulink.utils.decorators as decorators_mod
    import ulink.flows.indirect_testing_algorithm as ind

    lk = MagicMock()
    lk.linker_status = "CLOSE"
    with pytest.raises(decorators_mod.UnexpectedLinkerStatus):
        ind.send_actions(lk, {"a": 1})


def test_consume_returns_records_and_flushes():
    import ulink.flows.indirect_testing_algorithm as ind

    lk = _linker_open(new_data_list=[{"step": 0}])
    assert ind.consume(lk) == [{"step": 0}]
    lk.flush_data.assert_called_once()


def test_consume_stops_linker_when_flush_raises():
    import ulink.flows.indirect_testing_algorithm as ind

    lk = _linker_open(new_data_list=[])
    lk.flush_data.side_effect = ValueError("flush failed")
    with pytest.raises(ValueError, match="flush failed"):
        ind.consume(lk)
    lk.stop.assert_called_once()


def test_producer_starts_linker():
    import ulink.flows.indirect_testing_algorithm as ind

    lk = MagicMock()
    ind.producer(lk)
    lk.start.assert_called_once()


def test_producer_stops_linker_when_start_raises():
    import ulink.flows.indirect_testing_algorithm as ind

    lk = MagicMock()
    lk.start.side_effect = OSError("start failed")
    with pytest.raises(OSError, match="start failed"):
        ind.producer(lk)
    lk.stop.assert_called_once()


def test_consumer_instantiates_algorithm_with_config_and_extra_kwargs():
    import ulink.flows.indirect_testing_algorithm as ind

    lk = _linker_open(new_data_list=[{"x": 1}], flush_data=MagicMock())
    seen = {}

    class _Alg:
        def __init__(self, consume, send_actions, config_path, **kwargs):
            seen["config_path"] = config_path
            seen["extra"] = kwargs.copy()

        def run(self):
            pass

    with patch.object(ind.SEM, "acquire", lambda *a, **k: True):
        ind.consumer(lk, _Alg, config_path="my_config.yaml", mode="test")

    assert seen["config_path"] == "my_config.yaml"
    assert seen["extra"] == {"mode": "test"}


def test_consumer_run_invokes_consume_and_send_actions():
    import ulink.flows.indirect_testing_algorithm as ind

    lk = _linker_open(new_data_list=[99], flush_data=MagicMock())

    class _Alg:
        def __init__(self, consume, send_actions, config_path, **kwargs):
            self._consume = consume
            self._send = send_actions

        def run(self):
            assert self._consume() == [99]
            with patch.object(ind, "always_release_and_lock"):
                self._send({"act": 1})

    with patch.object(ind.SEM, "acquire", lambda *a, **k: True):
        ind.consumer(lk, _Alg, config_path="c.yaml")

    lk.flush_data.assert_called()
    assert lk.actions == {"act": 1}
