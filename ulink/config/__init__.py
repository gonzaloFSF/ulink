"""
This module is to load all the needed config from all source configs
"""
import os
from .ssm import get_config_ssm
from dynaconf import Dynaconf
from ulink.utils.constants import AWS_DEFAULT_REGION, DEFAULT_MAX_RUNS, DEFAULT_FLOW_TYPE, DEFAULT_LINKER_TYPE, DEFAULT_NUMBER_OF_PROCESS, DEFAULT_TRACKER_TYPE


def __set_settings_default_values(settings:dict):
    """
    Add settings default values if they are not setted 
    """
    
    if not settings.get("LINKER_TYPE"):
        settings['LINKER_TYPE'] = DEFAULT_LINKER_TYPE
    
    if not settings.get("FLOW_TYPE"):
        settings['FLOW_TYPE'] = DEFAULT_FLOW_TYPE

    if not settings.get("MAX_RUNS"):
        settings['MAX_RUNS'] = DEFAULT_MAX_RUNS
    
    if not settings.get("NUMBER_OF_PROCESS"):
        settings['NUMBER_OF_PROCESS'] = DEFAULT_NUMBER_OF_PROCESS

    if not settings.get("EXPERIMENT_NAME"):
        settings['EXPERIMENT_NAME'] = DEFAULT_FLOW_TYPE

    if not settings.get("TRACKER_TYPE"):
        settings['TRACKER_TYPE'] = DEFAULT_TRACKER_TYPE

def __set_environ_with_needed_values(settings:dict):
    """
    Add all environ variables that other libraries will be need
    to work. For example wandb need "WANDB_API_KEY" enviroment variable
    to work.
    """

    
    if settings.get("WANDB_API_KEY"):
        os.environ['WANDB_API_KEY'] = settings.get("WANDB_API_KEY")

    # This is to avoid error with boto libraries

    if not os.environ.get("AWS_DEFAULT_REGION"):
        os.environ['AWS_DEFAULT_REGION'] = AWS_DEFAULT_REGION


def __load_config():
    """
    This function is for merge all the sources configurations 
    and centralized in a one Dynaconf object. If you set RUN_MODE env 
    variable with "LOCAL" then the WANDB_API_KEY need to be added in the environment.
    """

    settings = Dynaconf()
    settings_dict = {**dict(os.environ)}

    if settings_dict.get("RUN_MODE") != "LOCAL":
        settings_dict.update(get_config_ssm(settings_dict))

    __set_settings_default_values(settings_dict)
    
    settings.update(settings_dict)

    return settings

SETTINGS = __load_config()
__set_environ_with_needed_values(SETTINGS)
