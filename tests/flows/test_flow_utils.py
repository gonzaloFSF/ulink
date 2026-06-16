import threading
from unittest.mock import MagicMock

import pytest


def test_run_flow_raises_after_tracker(monkeypatch):
    import ulink.flows.utils as fu

    class _L:
        pass

    monkeypatch.setattr(fu, "linkerClass", lambda *a, **k: _L())
    monkeypatch.setattr(fu, "tracker", MagicMock())
    monkeypatch.setattr(
        fu,
        "launch_and_join_producer_and_consumer_threads",
        MagicMock(side_effect=RuntimeError("boom")),
    )

    with pytest.raises(RuntimeError, match="boom"):
        fu.run_flow(threading.Semaphore(0), MagicMock(), MagicMock())


def test_run_flow_success_finishes(monkeypatch):
    import ulink.flows.utils as fu

    monkeypatch.setattr(fu, "linkerClass", lambda *a, **k: object())
    tr = MagicMock()
    monkeypatch.setattr(fu, "tracker", tr)
    monkeypatch.setattr(fu, "launch_and_join_producer_and_consumer_threads", MagicMock())

    fu.run_flow(threading.Semaphore(0), MagicMock(), MagicMock())
    tr.start_run.assert_called_once()
    tr.finish.assert_called_once()
