import ulink


class SetpointAlgorithm:

    def __init__(self, config_path: str, **_):
        self.config_path = config_path

    def get_actions(self, records: list):
        return {"Heatpump Setpoint Action": 21.0}


CONFIG_FILE = "examples/integrations/config.json"

# Requires LINKER_TYPE=INTEGRATIONS, FLOW_TYPE=TESTING_ALGORITHM and the device
# trigger variables for at least one siapi device (Shelly / Airzone / Nibe / Daikin).
ulink.launch_flows(
    config_path=CONFIG_FILE,
    algorithm_classes=[SetpointAlgorithm],
    call_mode="SERIAL",
)
