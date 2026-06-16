from unittest.mock import patch

import pandas as pd

import ulink.services.trackers.local_tracker as local_tracker_mod


def test_local_tracker_start_experiment_only_calls_flow():
    seen = {}

    def _flow(**cfg):
        seen.update(cfg)

    t = local_tracker_mod.LocalTracker()
    t.start_experiment({"k": 1}, _flow)
    assert seen == {"k": 1}


def test_local_tracker_artifacts_and_metrics(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    fake_settings = type("S", (), {"EXPERIMENT_NAME": "my_experiment"})()
    with patch.object(local_tracker_mod, "SETTINGS", fake_settings):
        t = local_tracker_mod.LocalTracker()
        t.start_run()
    run_id = t.run
    assert len(run_id) == 32

    art = tmp_path / ".ulink_artifacts" / f"my_experiment_{run_id}" / "artifacts"
    assert art.is_dir()

    t.log_metrics({"step": 0, "loss": 0.5})
    t.log_metrics({"step": 1, "loss": 0.1})

    f = tmp_path / "sample.txt"
    f.write_text("data")
    t.log_artifact(str(f))

    t.log_params({"ignored": True})

    t.finish()

    metrics_path = art / "metrics.xlsx"
    out = pd.read_excel(metrics_path, engine="openpyxl").to_dict("records")
    assert out == [
        {"step": 0, "loss": 0.5},
        {"step": 1, "loss": 0.1},
    ]
    assert (art / "sample.txt").read_text() == "data"
