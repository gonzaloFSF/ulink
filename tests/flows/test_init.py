import importlib


def _reload_flow(clear_ulink_modules):
    clear_ulink_modules()
    return importlib.import_module("ulink.flows")


def test_flow_routes_testing_algorithm(clear_ulink_modules, monkeypatch):
    monkeypatch.setenv("FLOW_TYPE", "TESTING_ALGORITHM")
    fl = _reload_flow(clear_ulink_modules)
    assert fl.flow.__name__ == "main"
    assert fl.flow.__module__ == "ulink.flows.testing_algorithm"


def test_flow_routes_indirect(clear_ulink_modules, monkeypatch):
    monkeypatch.setenv("FLOW_TYPE", "INDIRECT_TESTING_ALGORITHM")
    fl = _reload_flow(clear_ulink_modules)
    assert fl.flow.__module__ == "ulink.flows.indirect_testing_algorithm"
