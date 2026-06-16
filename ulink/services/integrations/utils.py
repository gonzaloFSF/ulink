"""Action dispatch from the integrations service to siapi devices.

Each action is resolved by the pair (device role, control type) and applied
directly on the device that owns that role, without any mediating legacy layer.
"""
from typing import Any
from ulink.services.integrations.globals import KEY_KEY, VALUE_KEY
from ulink.utils.enums import IntegrationDeviceRole, IntegrationActionControlType


def _set_heatpump_setpoint(device: Any, value: float, **_) -> None:

    device.setpoint = value


def _set_heatpump_power(device: Any, value: bool, **_) -> None:

    device.power = value


def _set_flowcontrol_flow_status(device: Any, key: str, value: bool, **_) -> None:

    device.set_flow_status(device_id=key, value=value)


_ACTIONS_MAP = {
    (IntegrationDeviceRole.HEATPUMP.value, IntegrationActionControlType.SETPOINT.value): _set_heatpump_setpoint,
    (IntegrationDeviceRole.HEATPUMP.value, IntegrationActionControlType.POWER.value): _set_heatpump_power,
    (IntegrationDeviceRole.FLOWCONTROL.value, IntegrationActionControlType.FLOW_STATUS.value): _set_flowcontrol_flow_status,
}


def set_device_action(devices: dict, type: str, control_type: str, **action_data) -> None:
    """Apply one action to the device that owns *type* using its *control_type*.

    Args:
        devices: Role-keyed map of siapi devices (for example ``"heatpump"`` ->
            heat pump device, ``"flowcontrol"`` -> flow control device).
        type: Device role that owns the action; must be a key of *devices* and a
            value of :class:`~ulink.utils.enums.IntegrationDeviceRole`.
        control_type: Concrete control to apply; a value of
            :class:`~ulink.utils.enums.IntegrationActionControlType`.
        action_data: Extra keyword arguments forwarded to the action handler
            (typically ``key`` for the actuator id and ``value`` for the target).

    Raises:
        KeyError: If *type* is not configured in *devices* or the
            (*type*, *control_type*) pair has no registered handler.
    """

    device = devices[type]
    action = _ACTIONS_MAP[(type, control_type)]

    action(device, **action_data)
