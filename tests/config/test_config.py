import importlib
import os

import pytest


@pytest.mark.parametrize(
    "update_env, flow_key, linker_key",
    [
        (
            {"LINKER_TYPE": "", "FLOW_TYPE": ""},
            "testing_algorithm_main",
            "EplusLink",
        ),
        (
            {"LINKER_TYPE": "INTEGRATIONS", "FLOW_TYPE": "TESTING_ALGORITHM"},
            "testing_algorithm_main",
            "IntegrationsLink",
        ),
        (
            {"LINKER_TYPE": "EPLUS", "FLOW_TYPE": "TESTING_ALGORITHM"},
            "testing_algorithm_main",
            "EplusLink",
        ),
        (
            {"LINKER_TYPE": "INTEGRATIONS", "FLOW_TYPE": "INDIRECT_TESTING_ALGORITHM"},
            "indirect_testing_algorithm_main",
            "IntegrationsLink",
        ),
        (
            {"LINKER_TYPE": "EPLUS", "FLOW_TYPE": "INDIRECT_TESTING_ALGORITHM"},
            "indirect_testing_algorithm_main",
            "EplusLink",
        ),
    ],
)
def test_config(clear_ulink_modules, update_env, flow_key, linker_key):
    os.environ.update(update_env)
    clear_ulink_modules()

    linkers = importlib.import_module("ulink.linkers")
    flows = importlib.import_module("ulink.flows")

    expected_linker_mod = {
        "EplusLink": "ulink.linkers.eplus",
        "IntegrationsLink": "ulink.linkers.integrations",
    }[linker_key]
    expected_flow_mod = {
        "testing_algorithm_main": "ulink.flows.testing_algorithm",
        "indirect_testing_algorithm_main": "ulink.flows.indirect_testing_algorithm",
    }[flow_key]

    assert linkers.linkerClass.__module__ == expected_linker_mod
    assert flows.flow.__module__ == expected_flow_mod
