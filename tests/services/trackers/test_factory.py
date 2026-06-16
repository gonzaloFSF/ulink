import importlib


def test_tracker_factory_wandb(clear_ulink_modules, monkeypatch):
    monkeypatch.setenv("TRACKER_TYPE", "WANDB")
    clear_ulink_modules()
    m = importlib.import_module("ulink.services.trackers")
    assert m.tracker.__class__.__name__ == "WandbTracker"


def test_tracker_factory_mlflow(clear_ulink_modules, monkeypatch):
    monkeypatch.setenv("TRACKER_TYPE", "MLFLOW")
    clear_ulink_modules()
    m = importlib.import_module("ulink.services.trackers")
    assert m.tracker.__class__.__name__ == "MlflowTracker"


def test_tracker_factory_local(clear_ulink_modules, monkeypatch):
    monkeypatch.setenv("TRACKER_TYPE", "LOCAL")
    clear_ulink_modules()
    m = importlib.import_module("ulink.services.trackers")
    assert m.tracker.__class__.__name__ == "LocalTracker"
