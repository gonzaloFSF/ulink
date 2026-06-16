import importlib
import random
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

WEATHER_FILE = "tests/services/files/SWE_Stockholm.Arlanda.024600_IWEC.epw"
IDF_FILE = "tests/services/files/autobalance_stockholm_model.idf"
IDF_REQUIRED_INPUTS = {
    "type": "Zone Mean Air Temperature",
    "key": "FirstFloor:Kitchen",
    "name": "coldwater_air",
}
IDF_REQUIRED_OUTPUTS = {
    "type": "System Node Temperature",
    "control_type": "Temperature",
    "key": "DHW Loop Supply Side Inlet Branch Pipe Outlet",
    "name": "coldwater_pipe",
}
IDF_JINJA_VARIABLES = ["sizingperiod_designday_value"]
RANDDOM = str(random.random())


def test_eplus_service():
    counter = 0
    service = None

    def wandb_config_get_side_effect(*args):
        return {"sizingperiod_designday_value": RANDDOM}

    def eplus_utils_load_handler_side_effect(*args):
        nonlocal counter
        assert (args[0] == [IDF_REQUIRED_INPUTS]) if counter == 0 else (args[0] == [IDF_REQUIRED_OUTPUTS])
        counter += 1

    def runtime_run_energyplus_side_effect(*args):
        nonlocal service
        assert args[1] == ["-w", WEATHER_FILE, "-d", "out", service.proccess_idf_file]
        return 0

    new_class = MagicMock()
    new_class.exchange.day_of_month = lambda *args: 15
    new_class.exchange.month = lambda *args: 2
    new_class.exchange.hour = lambda *args: 22
    new_class.exchange.minutes = lambda *args: 37
    new_class.exchange.num_time_steps_in_hour = lambda *args: 12
    new_class.exchange.year = lambda *args: 12
    new_class.exchange.api_data_fully_ready = lambda *args: True
    new_class.exchange.get_variable_handle = lambda *a, **k: 1
    new_class.exchange.get_actuator_handle = lambda *a, **k: 1
    new_class.exchange.get_variable_value = lambda *a, **k: 0.0
    new_class.exchange.set_actuator_value = lambda *a, **k: None
    new_class.runtime.run_energyplus = runtime_run_energyplus_side_effect
    eplus_patch = patch("pyenergyplus.api.EnergyPlusAPI", lambda: new_class)

    eplus_patch.start()

    with patch("wandb.config.get", side_effect=wandb_config_get_side_effect):
        with patch("ulink.services.eplus.service.load_handler", side_effect=eplus_utils_load_handler_side_effect):

            service = importlib.import_module("ulink.services.eplus.service").EplusService(
                lambda _s: None,
                lambda _s: None,
                lambda: None,
                WEATHER_FILE,
                IDF_FILE,
                [IDF_REQUIRED_INPUTS],
                [],
                [IDF_REQUIRED_OUTPUTS],
                IDF_JINJA_VARIABLES,
            )
            service.start()
            service.load_handlers(service.state)
            assert RANDDOM in open(service.proccess_idf_file).read()
            assert datetime(12, 2, 15, 22, 30) == service.get_datetime_of_eplus_step(service.state)

    eplus_patch.stop()


def test_eplus_set_actions():
    new_class = MagicMock()
    new_class.exchange.set_actuator_value = MagicMock()
    new_class.runtime.callback_after_new_environment_warmup_complete = lambda *a, **k: None
    with patch("pyenergyplus.api.EnergyPlusAPI", lambda: new_class):
        svc = importlib.import_module("ulink.services.eplus.service").EplusService(
            lambda _s: None,
            lambda _s: None,
            lambda: None,
            WEATHER_FILE,
            IDF_FILE,
            [],
            [],
            [],
            None,
        )
        svc.out_handles = {"a": {"eplus_internal_key": 99}}
        svc.set_actions({"a": 3.3}, svc.state)
        new_class.exchange.set_actuator_value.assert_called_once()


def test_eplus_service_no_jinja():
    new_class = MagicMock()
    new_class.exchange.api_data_fully_ready = lambda *a, **k: False
    new_class.runtime.run_energyplus = lambda *a, **k: 0
    new_class.runtime.callback_after_new_environment_warmup_complete = lambda *a, **k: None

    with patch("pyenergyplus.api.EnergyPlusAPI", lambda: new_class):
        svc = importlib.import_module("ulink.services.eplus.service").EplusService(
            lambda _s: None,
            lambda _s: None,
            lambda: None,
            WEATHER_FILE,
            IDF_FILE,
            [],
            [],
            [],
            None,
        )
        assert svc.proccess_idf_file == IDF_FILE
        svc.load_handlers(svc.state)


def test_eplus_service_start_error():
    from ulink.utils.exceptions import EplusSimulationError

    new_class = MagicMock()
    new_class.runtime.run_energyplus = lambda *args: 10
    new_class.runtime.callback_after_new_environment_warmup_complete = lambda *a, **k: None
    eplus_patch = patch("pyenergyplus.api.EnergyPlusAPI", lambda: new_class)

    eplus_patch.start()

    with patch("wandb.config.get"):
        with pytest.raises(EplusSimulationError):
            importlib.import_module("ulink.services.eplus.service").EplusService(
                lambda _s: None,
                lambda _s: None,
                lambda: None,
                WEATHER_FILE,
                IDF_FILE,
                [IDF_REQUIRED_INPUTS],
                [],
                [IDF_REQUIRED_OUTPUTS],
                IDF_JINJA_VARIABLES,
            ).start()

    eplus_patch.stop()


def test_eplus_handler_error():
    from ulink.utils.exceptions import EplusSimulationHandlerError

    new_class = MagicMock()
    new_class.exchange.api_data_fully_ready = lambda *a, **k: True
    new_class.exchange.num_time_steps_in_hour = lambda *a, **k: 6
    new_class.exchange.get_variable_handle = lambda *a, **k: -1
    new_class.runtime.callback_after_new_environment_warmup_complete = lambda *a, **k: None
    new_class.runtime.callback_end_zone_timestep_after_zone_reporting = lambda *a, **k: None

    with patch("pyenergyplus.api.EnergyPlusAPI", lambda: new_class):
        svc = importlib.import_module("ulink.services.eplus.service").EplusService(
            lambda _s: None,
            lambda _s: None,
            lambda: None,
            WEATHER_FILE,
            IDF_FILE,
            [IDF_REQUIRED_INPUTS],
            [],
            [],
            None,
        )
        with pytest.raises(EplusSimulationHandlerError):
            svc.load_handlers(svc.state)


def test_handler_eplus_exceptions_decorator():
    from ulink.utils.decorators import handler_eplus_exceptions

    class _E:
        state = object()
        api = MagicMock()
        api.exchange.api_data_fully_ready = MagicMock(return_value=True)
        api.runtime.issue_severe = MagicMock()
        api.runtime.stop_simulation = MagicMock()

    e = _E()

    @handler_eplus_exceptions
    def boom(ep, *a, **k):
        raise RuntimeError("x")

    with pytest.raises(RuntimeError):
        boom(e)
    e.api.runtime.issue_severe.assert_called_once()
    e.api.runtime.stop_simulation.assert_called_once()
