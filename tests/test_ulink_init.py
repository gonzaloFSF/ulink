import os
import json
import pytest
from unittest.mock import MagicMock, patch


def test_launch_flows_merges_config_and_calls_tracker(tmp_path):
    import ulink

    cfg = {"required_inputs": [], "required_variables": [], "required_outputs": []}
    p = tmp_path / "c.json"
    p.write_text(json.dumps(cfg))

    flow_fn = MagicMock()
    tr = MagicMock()

    with patch("ulink.flows.flow", flow_fn):
        with patch("ulink.services.trackers.tracker", tr):
            ulink.launch_flows(str(p), extra=1)

    tr.start_experiment.assert_called_once()
    call_kw = tr.start_experiment.call_args
    merged = call_kw[0][0]
    assert merged["config_path"] == str(p)
    assert merged["extra"] == 1
    assert call_kw[0][1] is flow_fn


def test_launch_flows_without_runtime_settings_does_not_require_second_arg(tmp_path):
    import ulink

    p = tmp_path / "c.json"
    p.write_text(
        json.dumps({"required_inputs": [], "required_variables": [], "required_outputs": []})
    )

    with patch("ulink.flows.flow", MagicMock()):
        with patch("ulink.services.trackers.tracker", MagicMock()):
            ulink.launch_flows(str(p))


def test_launch_flows_invalid_runtime_setting_key_raises(tmp_path):
    import ulink

    p = tmp_path / "c.json"
    p.write_text(
        json.dumps({"required_inputs": [], "required_variables": [], "required_outputs": []})
    )

    with pytest.raises(ValueError, match="Invalid runtime setting"):
        ulink.launch_flows(str(p), runtime_settings={"NOT_A_VALID_SETTINGS_KEY": "x"})


def test_launch_flows_runtime_settings_merged_into_environ(tmp_path, monkeypatch):
    import ulink

    p = tmp_path / "c.json"
    p.write_text(
        json.dumps({"required_inputs": [], "required_variables": [], "required_outputs": []})
    )

    monkeypatch.setenv("FLOW_TYPE", "INDIRECT_TESTING_ALGORITHM")

    with patch("ulink.flows.flow", MagicMock()):
        with patch("ulink.services.trackers.tracker", MagicMock()):
            ulink.launch_flows(
                str(p),
                runtime_settings={"FLOW_TYPE": "TESTING_ALGORITHM"},
            )

    assert os.environ["FLOW_TYPE"] == "TESTING_ALGORITHM"


def test_launch_flows_empty_runtime_settings_skips_environ_update(tmp_path, monkeypatch):
    import ulink

    p = tmp_path / "c.json"
    p.write_text(
        json.dumps({"required_inputs": [], "required_variables": [], "required_outputs": []})
    )

    monkeypatch.setenv("FLOW_TYPE", "INDIRECT_TESTING_ALGORITHM")

    with patch("ulink.flows.flow", MagicMock()):
        with patch("ulink.services.trackers.tracker", MagicMock()):
            ulink.launch_flows(str(p), runtime_settings={})

    assert os.environ["FLOW_TYPE"] == "INDIRECT_TESTING_ALGORITHM"


def test_launch_flows_runtime_settings_seen_by_settings_on_first_config_load(
    tmp_path, clear_ulink_modules, monkeypatch
):

    clear_ulink_modules()
    import ulink

    p = tmp_path / "c.json"
    p.write_text(
        json.dumps({"required_inputs": [], "required_variables": [], "required_outputs": []})
    )

    ulink.launch_flows(
        str(p),
        runtime_settings={"FLOW_TYPE": "INDIRECT_TESTING_ALGORITHM"},
    )

    from ulink.config import SETTINGS

    assert SETTINGS.FLOW_TYPE == "INDIRECT_TESTING_ALGORITHM"


def test_launch_flows_with_config_dict_no_file(tmp_path):
    import ulink

    virtual = tmp_path / "not_read.json"
    cfg = {
        "required_inputs": [],
        "required_variables": [],
        "required_outputs": [],
        "config_path": str(virtual),
    }
    tr = MagicMock()

    with patch("ulink.flows.flow", MagicMock()):
        with patch("ulink.services.trackers.tracker", tr):
            ulink.launch_flows(config_dict=cfg, extra=3)

    tr.start_experiment.assert_called_once()
    merged = tr.start_experiment.call_args[0][0]
    assert merged["config_path"] == str(virtual)
    assert merged["extra"] == 3
    assert not virtual.exists()


def test_launch_flows_prefers_config_dict_over_file(tmp_path):
    import ulink

    p = tmp_path / "c.json"
    p.write_text(
        json.dumps(
            {
                "required_inputs": [],
                "required_variables": [],
                "required_outputs": [],
                "source": "file",
            }
        )
    )
    cfg = {
        "required_inputs": [],
        "required_variables": [],
        "required_outputs": [],
        "source": "dict",
        "config_path": str(p),
    }
    tr = MagicMock()

    with patch("ulink.flows.flow", MagicMock()):
        with patch("ulink.services.trackers.tracker", tr):
            ulink.launch_flows(str(p), config_dict=cfg)

    merged = tr.start_experiment.call_args[0][0]
    assert merged["source"] == "dict"


def test_launch_flows_neither_path_nor_dict_raises():
    import ulink

    with pytest.raises(ValueError, match="config_path or config_dict"):
        ulink.launch_flows()

