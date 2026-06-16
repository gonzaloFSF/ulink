from unittest.mock import MagicMock

import pytest

from ulink.services.integrations import utils
from ulink.utils.enums import IntegrationDeviceRole, IntegrationActionControlType


def test_set_device_action_heatpump_setpoint():
    heatpump = MagicMock()
    devices = {IntegrationDeviceRole.HEATPUMP.value: heatpump}

    utils.set_device_action(
        devices,
        type=IntegrationDeviceRole.HEATPUMP.value,
        control_type=IntegrationActionControlType.SETPOINT.value,
        value=21.0,
    )

    assert heatpump.setpoint == 21.0


def test_set_device_action_heatpump_power():
    heatpump = MagicMock()
    devices = {IntegrationDeviceRole.HEATPUMP.value: heatpump}

    utils.set_device_action(
        devices,
        type=IntegrationDeviceRole.HEATPUMP.value,
        control_type=IntegrationActionControlType.POWER.value,
        value=True,
    )

    assert heatpump.power is True


def test_set_device_action_flowcontrol_flow_status():
    flowcontrol = MagicMock()
    devices = {IntegrationDeviceRole.FLOWCONTROL.value: flowcontrol}

    utils.set_device_action(
        devices,
        type=IntegrationDeviceRole.FLOWCONTROL.value,
        control_type=IntegrationActionControlType.FLOW_STATUS.value,
        key="aabbccddeeff",
        value=False,
    )

    flowcontrol.set_flow_status.assert_called_once_with(device_id="aabbccddeeff", value=False)


def test_set_device_action_unknown_role_raises():
    devices = {IntegrationDeviceRole.HEATPUMP.value: MagicMock()}

    with pytest.raises(KeyError):
        utils.set_device_action(
            devices,
            type=IntegrationDeviceRole.FLOWCONTROL.value,
            control_type=IntegrationActionControlType.FLOW_STATUS.value,
            key="x",
            value=True,
        )
