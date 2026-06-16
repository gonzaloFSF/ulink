from types import SimpleNamespace
from unittest.mock import MagicMock, patch


def test_wandb_tracker_simple_run():
    import ulink.services.trackers.wandb_tracker as wt

    fake_settings = SimpleNamespace(PROJECT_NAME="p", ENTITY="e")

    t = wt.WandbTracker()
    t.experiment_name = "exp"
    with patch.object(wt, "SETTINGS", fake_settings):
        with patch("ulink.services.trackers.wandb_tracker.wandb") as w:
            w.util.generate_id.return_value = "id"
            w.init.return_value = MagicMock()
            t.start_run()
            t.log_metrics({"a": 1})
            t.log_params({"p": 1})
            with patch.object(t, "_WandbTracker__get_artifact", return_value=MagicMock()):
                t.log_artifact("/tmp")
            t.finish()
            w.log.assert_called()


def test_wandb_tracker_launch_function_invokes_sweep_agent():
    import ulink.services.trackers.wandb_tracker as wt

    t = wt.WandbTracker()
    flow = MagicMock()
    inner = t._WandbTracker__get_launch_function({"k": 1}, flow, True)
    with patch("ulink.services.trackers.wandb_tracker.wandb.agent") as ag:
        inner()
        ag.assert_called_once()


def test_wandb_tracker_no_sweep():
    import ulink.services.trackers.wandb_tracker as wt

    flow = MagicMock()
    t = wt.WandbTracker()
    t.experiment_name = "e"

    class Proc:
        def __init__(self, *a, **kw):
            self._target = kw.get("target")

        def start(self):
            self._target()

        def join(self):
            pass

    with patch.object(wt, "NUMBER_OF_PROCESS", 1):
        with patch("ulink.services.trackers.wandb_tracker.multiprocessing.Process", Proc):
            t.start_experiment({"k": 1}, flow, tunning=False)

    flow.assert_called_once()
