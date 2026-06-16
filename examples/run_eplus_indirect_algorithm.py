import ulink
from typing import Callable

class AlgorithmA():

    def __init__(self, consume:Callable, send_actions:Callable, config_path:str, **kargs):
        
        self.consume = consume
        self.send_actions = send_actions
        self.config_path = config_path

    def get_actions(self, records:list):
        
        return {}

    def run(self):

        while True:

            records = self.consume()
            actions = self.get_actions(records)
            self.send_actions(actions)
    

CONFIG_FILE = "examples/e+/config.json"

ulink.launch_flows(config_path=CONFIG_FILE, algorithm_class=AlgorithmA)