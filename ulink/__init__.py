import os
import json
from ulink.utils.enums import SettingsKey

_READ_FLAG = "r"
_CONFIG_PATH_KEY = "config_path"
_RUNTIME_SETTINGS_ERROR_MESSAGE = "Invalid runtime setting: {key}"
_MISSING_CONFIG_MESSAGE = "launch_flows requires either config_path or config_dict"

def __get_config(config_path:str) -> dict:
    """
    Get the config from the config path
    """

    str_config = open(config_path,_READ_FLAG).read()
    dict_config = json.loads(str_config)

    return dict_config

def __check_runtime_settings(runtime_settings:dict):
    """
    Check if the runtime settings are valid
    """

    if not runtime_settings:
        return False

    for key in runtime_settings:
        if key not in SettingsKey:
            raise ValueError(_RUNTIME_SETTINGS_ERROR_MESSAGE.format(key=key))

    return True


def launch_flows(config_path:str | None = None, config_dict:dict | None = None, runtime_settings:dict | None = None, **kargs):
    """
    Load domain config from *config_dict* or from the JSON file at *config_path*,
    optionally merge *runtime_settings* into ``os.environ`` (validated with
    :class:`~ulink.utils.enums.SettingsKey`), then start the tracker and flow.
    If both are given, *config_dict* is used and the file is not read.
    """

    if not config_path and not config_dict:
        raise ValueError(_MISSING_CONFIG_MESSAGE)

    if __check_runtime_settings(runtime_settings):
        
        os.environ.update(runtime_settings)

    if not config_dict:
        config_dict = __get_config(config_path)
        config_dict[_CONFIG_PATH_KEY] = config_path

    __start_experiment(config_dict, **kargs)

def __start_experiment(config_dict:dict, **kargs):
    """
    Start the experiment
    """

    from .flows import flow as _flow
    from .services.trackers import tracker as _tracker

    config_dict.update(kargs)
    _tracker.start_experiment(config_dict, _flow, **kargs)

    


