import importlib
from unittest.mock import MagicMock, patch

import pytest

HEATPUMP_SNAPSHOT = {
    "supply_temperature": 30.0,
    "return_temperature": 27.0,
    "power": True,
}


def _service_module():
    return importlib.import_module("ulink.services.integrations.service")


def _heatpump_stub(snapshot):
    class _Aidoo:
        @staticmethod
        def from_tokens(*_, **__):
            device = MagicMock()
            device.to_dict = lambda: dict(snapshot)
            return device

    return _Aidoo


def test_service_reads_full_entry_for_heatpump():
    service_module = _service_module()
    aidoo = _heatpump_stub(HEATPUMP_SNAPSHOT)
    kwargs = {
        "required_inputs": [{"type": "heatpump", "key": "supply_temperature", "name": "supply"}],
        "required_variables": [{"type": "heatpump", "key": "power", "name": "power"}],
        "required_outputs": [],
    }

    with patch.object(service_module, "AidooDevice", aidoo):
        service = service_module.IntegrationsService(**kwargs)
        entry = service.get_new_entry()

    assert set(entry) == {"supply", "power", "time"}
    assert entry["supply"] == 30.0
    assert entry["power"] is True
    assert isinstance(entry["time"], int)


def test_service_start_refreshes_devices():
    service_module = _service_module()
    device = MagicMock()
    device.to_dict = lambda: dict(HEATPUMP_SNAPSHOT)

    class _Aidoo:
        @staticmethod
        def from_tokens(*_, **__):
            return device

    kwargs = {"required_inputs": [], "required_variables": [], "required_outputs": []}

    with patch.object(service_module, "AidooDevice", _Aidoo):
        service = service_module.IntegrationsService(**kwargs)
        service.start()

    device.refresh_attributes.assert_called_once()


def test_to_dict_aggregates_role_and_time():
    service_module = _service_module()
    aidoo = _heatpump_stub(HEATPUMP_SNAPSHOT)
    kwargs = {"required_inputs": [], "required_variables": [], "required_outputs": []}

    with patch.object(service_module, "AidooDevice", aidoo):
        service = service_module.IntegrationsService(**kwargs)
        snapshot = service.to_dict()

    assert set(snapshot) == {"heatpump", "time"}
    assert snapshot["heatpump"] == HEATPUMP_SNAPSHOT
    assert isinstance(snapshot["time"], int)


def test_service_flattens_flowcontrol_list_by_id(monkeypatch, clear_ulink_modules):
    monkeypatch.setenv("SHELLY_USERNAME", "user")
    monkeypatch.setenv("SHELLY_HOST", "host")
    monkeypatch.setenv("SHELLY_USER_PASSWORD", "pwd")
    monkeypatch.setenv("SHELLY_CLIENT_ID", "client")
    clear_ulink_modules()

    service_module = _service_module()

    flowcontrol = MagicMock()
    flowcontrol.to_dict = lambda: [{"flow_status": True, "id": "aabbccddeeff"}]
    heatpump = MagicMock()
    heatpump.to_dict = lambda: {"power": False}

    class _Shelly:
        @staticmethod
        def from_credentials(*_, **__):
            return flowcontrol

    class _Aidoo:
        @staticmethod
        def from_tokens(*_, **__):
            return heatpump

    kwargs = {
        "required_inputs": [
            {"type": "flowcontrol", "key": "aabbccddeeff.flow_status", "name": "zone"}
        ],
        "required_variables": [{"type": "heatpump", "key": "power", "name": "power"}],
        "required_outputs": [],
    }

    with patch.object(service_module, "ShellyDevice", _Shelly):
        with patch.object(service_module, "AidooDevice", _Aidoo):
            service = service_module.IntegrationsService(**kwargs)
            entry = service.get_new_entry()

    assert set(entry) == {"zone", "power", "time"}
    assert entry["zone"] is True
    assert entry["power"] is False
    assert isinstance(entry["time"], int)


def test_set_actions_dispatches_to_device():
    service_module = _service_module()
    aidoo = _heatpump_stub({"setpoint": 20.0})
    kwargs = {
        "required_inputs": [],
        "required_variables": [],
        "required_outputs": [
            {"type": "heatpump", "control_type": "setpoint", "key": "setpoint", "name": "SP"}
        ],
    }

    with patch.object(service_module, "AidooDevice", aidoo):
        with patch.object(service_module, "set_device_action") as set_action:
            service = service_module.IntegrationsService(**kwargs)
            service.set_actions({"SP": 21.0})

    set_action.assert_called_once_with(
        service.devices,
        type="heatpump",
        control_type="setpoint",
        key="setpoint",
        name="SP",
        value=21.0,
    )


def test_service_without_devices_raises(monkeypatch, clear_ulink_modules):
    for key in [
        "AIRZONE_ACCESS_TOKEN",
        "AIRZONE_USERNAME",
        "NIBE_ACCESS_TOKEN",
        "DAIKIN_AUTH_CODE",
        "SHELLY_USERNAME",
    ]:
        monkeypatch.delenv(key, raising=False)
    clear_ulink_modules()

    service_module = _service_module()

    with pytest.raises(ValueError, match="No integration devices configured"):
        service_module.IntegrationsService(
            required_inputs=[], required_variables=[], required_outputs=[]
        )
