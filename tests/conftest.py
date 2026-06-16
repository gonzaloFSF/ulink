import json
import os
import sys
import types
from unittest.mock import MagicMock

import boto3
import pytest
from moto import mock_ssm


def _install_vendor_stubs():
    """Private packages (git-only in production) must exist before importing ulink."""
    if "pyenergyplus" not in sys.modules:
        sys.modules["pyenergyplus"] = types.ModuleType("pyenergyplus")
        api_mod = types.ModuleType("pyenergyplus.api")
        api_mod.EnergyPlusAPI = MagicMock  # patched in tests; must exist for patch() target
        sys.modules["pyenergyplus.api"] = api_mod
    if "wandb" not in sys.modules:
        sys.modules["wandb"] = MagicMock()
    if "siapi" not in sys.modules:
        siapi = types.ModuleType("siapi")

        class _Dev:
            @staticmethod
            def from_credentials(*_, **__):
                return MagicMock()

            @staticmethod
            def from_tokens(*_, **__):
                return MagicMock()

            @staticmethod
            def from_auth_code(*_, **__):
                return MagicMock()

        siapi.ShellyDevice = _Dev
        siapi.AidooDevice = _Dev
        siapi.NibeDevice = _Dev
        siapi.DaikinDevice = _Dev
        sys.modules["siapi"] = siapi


_install_vendor_stubs()


def _apply_default_test_env():
    """Must run before any `ulink` import (see Dynaconf SETTINGS at import time).

    pytest-xdist workers collect tests (importing test modules that pull in ulink)
    before session-scoped fixtures run; session fixtures alone are too late.
    """
    os.environ["SSM_PARAMETER_PATH"] = "/ulink"
    os.environ["SSM_PARAMETER_NAME"] = "/ulink/config"
    os.environ["RUN_MODE"] = "LOCAL"
    os.environ.setdefault("AWS_DEFAULT_REGION", "eu-west-1")
    os.environ["WANDB_API_KEY"] = "WANDB_API_KEY_TEST"
    os.environ["PROJECT_NAME"] = "mock-project"
    os.environ["ENTITY"] = "mock-entity"
    os.environ["SWEEP_ID"] = "mock-sweep-id"
    os.environ["LINKER_TYPE"] = "INTEGRATIONS"
    os.environ["FLOW_TYPE"] = "TESTING_ALGORITHM"
    os.environ["AIRZONE_ACCESS_TOKEN"] = "AIRZONE_ACCESS_TOKEN_TEST"
    os.environ["AIRZONE_HOST"] = "api.airzone.com"
    os.environ["AIRZONE_DEVICE_ID"] = "AIRZONE_DEVICE_ID_TEST"
    os.environ["AIRZONE_REFRESH_TOKEN"] = "AIRZONE_REFRESH_TOKEN_TEST"
    os.environ["AIRZONE_CLIENT_ID"] = "AIRZONE_CLIENT_ID_TEST"
    os.environ["AIRZONE_CLIENT_SECRET"] = "AIRZONE_CLIENT_SECRET_TEST"


def pytest_configure(config):
    _apply_default_test_env()


@pytest.fixture(scope="session")
def global_env_variables():
    _apply_default_test_env()


@pytest.fixture(scope="session", autouse=True)
def mock_modules_session():
    """Re-apply stubs on xdist workers (import hook also runs on parent)."""
    _install_vendor_stubs()


@pytest.fixture(scope="session", autouse=True)
def add_ssm_config(global_env_variables):
    with mock_ssm():
        ssm = boto3.client("ssm")
        ssm_parameter_name = f"{os.environ['SSM_PARAMETER_NAME']}"
        ssm_parameter_values = json.dumps(
            {
                "WANDB_API_KEY": "WANDB_API_KEY_TEST",
                "UAS_API_KEY": "UAS_API_KEY_TEST",
            }
        )
        ssm.put_parameter(Name=ssm_parameter_name, Value=ssm_parameter_values, Type="String")
        yield ssm


@pytest.fixture()
def clear_ulink_modules():
    def _clear():
        for key in list(sys.modules):
            if key == "ulink" or key.startswith("ulink."):
                del sys.modules[key]

    return _clear
