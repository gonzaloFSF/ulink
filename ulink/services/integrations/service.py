"""Read observations and apply actions over siapi devices directly.

Replaces the former mediated service: instead of attaching satellite
devices to a central aggregator, this service keeps a role-keyed map of siapi
devices ("heatpump", "flowcontrol") and exposes the same read/write contract the
linker expects (``start`` / ``get_new_entry`` / ``set_actions``).
"""
import jmespath
from typing import Union
from datetime import datetime
from siapi import ShellyDevice, AidooDevice, NibeDevice, DaikinDevice
from ulink.config import SETTINGS
from ulink.utils.enums import IntegrationDeviceRole
from ulink.services.integrations.utils import set_device_action
from ulink.services.integrations.globals import (
    TYPE_KEY,
    KEY_KEY,
    NAME_KEY,
    VALUE_KEY,
    ID_KEY,
    TIME_KEY,
    SYSTEM_KEY,
    OBSERVATION_SEARCH_FORMAT,
)

SHELLY_USERNAME_KEY = "SHELLY_USERNAME"
AIDOO_USERNAME_KEY = "AIRZONE_USERNAME"
AIDOO_TOKEN_KEY = "AIRZONE_ACCESS_TOKEN"
NIBE_TOKEN_KEY = "NIBE_ACCESS_TOKEN"
DAIKIN_TOKEN_KEY = "DAIKIN_AUTH_CODE"
_NO_DEVICES_MESSAGE = "No integration devices configured"


class IntegrationsService:
    """Collect observations and apply actions over configured siapi devices."""

    def __init__(
            self,
            *_,
            required_inputs: list,
            required_variables: list,
            required_outputs: list = [],
            **__
            ):

        self.devices = self.__build_devices()
        self.observations = required_inputs + required_variables
        self.actions_config = self.__index_outputs_by_name(required_outputs)

    def __build_aidoo_from_credentials(self) -> AidooDevice:

        return AidooDevice.from_credentials(
            host=SETTINGS.AIRZONE_HOST,
            username=SETTINGS.AIRZONE_USERNAME,
            user_password=SETTINGS.AIRZONE_USER_PASSWORD,
            device_id=SETTINGS.AIRZONE_DEVICE_ID,
            client_id=SETTINGS.AIRZONE_CLIENT_ID,
            client_secret=SETTINGS.AIRZONE_CLIENT_SECRET,
        )

    def __build_aidoo_from_tokens(self) -> AidooDevice:

        return AidooDevice.from_tokens(
            host=SETTINGS.AIRZONE_HOST,
            device_id=SETTINGS.AIRZONE_DEVICE_ID,
            access_token=SETTINGS.AIRZONE_ACCESS_TOKEN,
            refresh_token=SETTINGS.AIRZONE_REFRESH_TOKEN,
            client_id=SETTINGS.AIRZONE_CLIENT_ID,
            client_secret=SETTINGS.AIRZONE_CLIENT_SECRET,
        )

    def __build_nibe(self) -> NibeDevice:

        return NibeDevice.from_tokens(
            host=SETTINGS.NIBE_HOST,
            device_id=SETTINGS.NIBE_DEVICE_ID,
            access_token=SETTINGS.NIBE_ACCESS_TOKEN,
            refresh_token=SETTINGS.NIBE_REFRESH_TOKEN,
            client_id=SETTINGS.NIBE_CLIENT_ID,
            client_secret=SETTINGS.NIBE_CLIENT_SECRET,
        )

    def __build_daikin(self) -> DaikinDevice:

        return DaikinDevice.from_auth_code(
            auth_host=SETTINGS.DAIKIN_AUTH_HOST,
            api_host=SETTINGS.DAIKIN_API_HOST,
            device_id=SETTINGS.DAIKIN_DEVICE_ID,
            auth_code=SETTINGS.DAIKIN_AUTH_CODE,
            redirect_uri=SETTINGS.DAIKIN_REDIRECT_URI,
            client_id=SETTINGS.DAIKIN_CLIENT_ID,
            client_secret=SETTINGS.DAIKIN_CLIENT_SECRET,
        )

    def __build_flowcontrol(self) -> Union[ShellyDevice, None]:

        if not SETTINGS.get(SHELLY_USERNAME_KEY):
            return None

        return ShellyDevice.from_credentials(
            host=SETTINGS.SHELLY_HOST,
            username=SETTINGS.SHELLY_USERNAME,
            sha1_password=SETTINGS.SHELLY_USER_PASSWORD,
            client_id=SETTINGS.SHELLY_CLIENT_ID,
        )

    def __build_heatpump(self) -> Union[AidooDevice, NibeDevice, DaikinDevice, None]:

        if SETTINGS.get(AIDOO_USERNAME_KEY):
            return self.__build_aidoo_from_credentials()

        if SETTINGS.get(AIDOO_TOKEN_KEY):
            return self.__build_aidoo_from_tokens()

        if SETTINGS.get(NIBE_TOKEN_KEY):
            return self.__build_nibe()

        if SETTINGS.get(DAIKIN_TOKEN_KEY):
            return self.__build_daikin()

        return None

    def __build_devices(self) -> dict:

        flowcontrol = self.__build_flowcontrol()
        heatpump = self.__build_heatpump()
        devices = {}

        if flowcontrol:
            devices[IntegrationDeviceRole.FLOWCONTROL.value] = flowcontrol

        if heatpump:
            devices[IntegrationDeviceRole.HEATPUMP.value] = heatpump

        if not devices:
            raise ValueError(_NO_DEVICES_MESSAGE)

        return devices

    def __index_outputs_by_name(self, required_outputs: list) -> dict:

        return {
            required_output[NAME_KEY]: required_output
            for required_output in required_outputs
        }

    def __format_list_fields(self, entry: dict) -> dict:

        list_fields = {
            key: value
            for key, value in entry.items()
            if isinstance(value, list)
        }

        entry.update(
            {
                key: {item[ID_KEY]: item for item in value}
                for key, value in list_fields.items()
            }
        )

        return entry

    def __format_system_data(self, data: dict) -> dict:

        format_data = {
            key: value
            for key, value in data.items()
            if isinstance(value, (dict, list))
        }

        system_fields = {
            key: value
            for key, value in data.items()
            if not isinstance(value, (dict, list))
        }

        format_data[SYSTEM_KEY] = system_fields

        return format_data

    def __plane_data(self, data: dict) -> dict:

        format_data = self.__format_list_fields(data)
        format_data = self.__format_system_data(format_data)

        return {
            observation[NAME_KEY]: jmespath.search(
                OBSERVATION_SEARCH_FORMAT.format(
                    type=observation[TYPE_KEY],
                    key=observation[KEY_KEY],
                ),
                format_data,
            )
            for observation in self.observations
        }

    def __refresh_devices(self) -> None:

        for device in self.devices.values():
            device.refresh_attributes()

    def to_dict(self) -> dict:
        """Aggregate the snapshot of every device under its role plus a timestamp.

        Returns:
            dict: A mapping with one entry per configured role (for example
            ``"heatpump"`` -> heat pump ``to_dict`` and ``"flowcontrol"`` ->
            flow control ``to_dict``) and a ``"time"`` key holding the current
            epoch seconds at the moment the snapshot is built.
        """

        snapshot = {
            role: device.to_dict()
            for role, device in self.devices.items()
        }
        snapshot[TIME_KEY] = int(datetime.now().timestamp())

        return snapshot

    def start(self) -> None:
        """Prime every configured device by refreshing its attributes once."""

        self.__refresh_devices()

    def get_new_entry(self) -> dict:
        """Read every device and return a flattened observation entry.

        Refreshes all devices, builds the aggregated snapshot, flattens it
        according to the configured observations (each resolved with the
        ``{type}.{key}`` jmespath expression), and attaches the read timestamp.

        Returns:
            dict: Observation values keyed by their logical ``name`` plus a
            ``"time"`` key with the epoch seconds of the read.
        """

        self.__refresh_devices()
        data = self.to_dict()
        entry = self.__plane_data(data)
        entry[TIME_KEY] = data[TIME_KEY]

        return entry

    def set_actions(self, actions: dict) -> None:
        """Apply each named action to its target device.

        Args:
            actions: Mapping of action ``name`` (as declared in
                ``required_outputs``) to the value to apply. Each name is
                resolved to its configured ``type`` / ``control_type`` / ``key``
                and dispatched to the owning device.
        """

        for action_name, action_value in actions.items():
            action_data = {
                VALUE_KEY: action_value,
                **self.actions_config[action_name],
            }
            set_device_action(self.devices, **action_data)
