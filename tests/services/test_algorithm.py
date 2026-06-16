from ulink.services.algorithm import Algorithm
from ulink.utils.enums import AlgorithmCallModes


def test_algorithm_parallel_merge():
    class A1:
        def __init__(self, config_path, **_):
            pass

        def get_actions(self, records):
            return {"a": 1}

    class A2:
        def __init__(self, config_path, **_):
            pass

        def get_actions(self, records):
            return {"b": 2}

    alg = Algorithm([A1, A2], config_path="cfg", call_mode=AlgorithmCallModes.PARALLEL.value)
    assert alg.get_actions([]) == {"a": 1, "b": 2}


def test_algorithm_serial_pipeline():
    class A1:
        def __init__(self, config_path, **_):
            pass

        def get_actions(self, records):
            return {"stage": records.get("n", 0) + 1}

    class A2:
        def __init__(self, config_path, **_):
            pass

        def get_actions(self, records):
            return {"out": records["stage"] * 2}

    alg = Algorithm([A1, A2], config_path="cfg", call_mode=AlgorithmCallModes.SERIAL.value)
    assert alg.get_actions({"n": 1}) == {"out": 4}
