import ulink

class AlgorithmA:

    def __init__(self, config_path: str, **_):
        self.config_path = config_path

    def get_actions(self, records: list):
        return {"a": 10}


class AlgorithmB:

    def __init__(self, config_path: str, **_):
        self.config_path = config_path

    def get_actions(self, records: list):
        return {"b": 11}

CONFIG_FILE = "examples/e+/config.json"

ulink.launch_flows(
    config_path=CONFIG_FILE,
    algorithm_classes=[AlgorithmA, AlgorithmB],
    call_mode="SERIAL",
)