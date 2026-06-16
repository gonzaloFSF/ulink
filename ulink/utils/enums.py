from enum import Enum


class SettingsKey(Enum):
    """ulink routing / runtime configuration keys allowed for :func:`~ulink.config.apply_runtime_settings`.

    Integration secrets (Shelly, Airzone, Nibe, Daikin, etc.) are normal environment variables only, not listed here.
    """

    AWS_DEFAULT_REGION = "AWS_DEFAULT_REGION"
    ENTITY = "ENTITY"
    EXPERIMENT_NAME = "EXPERIMENT_NAME"
    FLOW_TYPE = "FLOW_TYPE"
    LINKER_TYPE = "LINKER_TYPE"
    MAX_RUNS = "MAX_RUNS"
    MLFLOW_TRACKING_URI = "MLFLOW_TRACKING_URI"
    NUMBER_OF_PROCESS = "NUMBER_OF_PROCESS"
    PROJECT_NAME = "PROJECT_NAME"
    RUN_MODE = "RUN_MODE"
    SSM_PARAMETER_NAME = "SSM_PARAMETER_NAME"
    SSM_PARAMETER_PATH = "SSM_PARAMETER_PATH"
    SWEEP_ID = "SWEEP_ID"
    TRACKER_TYPE = "TRACKER_TYPE"
    WANDB_API_KEY = "WANDB_API_KEY"


class TrackerTypes(Enum):
    WANDB = "WANDB"
    MLFLOW = "MLFLOW"
    LOCAL = "LOCAL"


class FlowTypes(Enum):
    TESTING_ALGORITHM = "TESTING_ALGORITHM"
    INDIRECT_TESTING_ALGORITHM = "INDIRECT_TESTING_ALGORITHM"


class LinkerTypes(Enum):
    EPLUS = "EPLUS"
    INTEGRATIONS = "INTEGRATIONS"


class LinkerStatus(Enum):
    OPEN = "OPEN"
    CLOSE = "CLOSE"


class ErrorMessage(Enum):
    START_SIMULATION_ERROR = "Error starting the simulation"
    GENERAL_SIMULATION_ERROR = "General Error in simulation"


class IntegrationDeviceRole(Enum):
    HEATPUMP = "heatpump"
    FLOWCONTROL = "flowcontrol"


class IntegrationActionControlType(Enum):
    SETPOINT = "setpoint"
    POWER = "power"
    FLOW_STATUS = "flow_status"


class AlgorithmCallModes(Enum):
    SERIAL = "SERIAL"
    PARALLEL = "PARALLEL"
