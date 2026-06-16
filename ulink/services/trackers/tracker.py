from typing import Any, Callable
from abc import ABC, abstractmethod



class Tracker(ABC):

    @property
    @abstractmethod
    def run() -> Any: ...

    @property
    @abstractmethod
    def experiment_name() -> str: ...
    
    @abstractmethod
    def start_experiment(self, dict_config:dict, flow:Callable, **_): ...

    @abstractmethod
    def start_run(): ...

    @abstractmethod
    def log_metrics(self, metrics:dict): ...

    @abstractmethod
    def log_params(self, params:dict): ...

    @abstractmethod
    def log_artifact(self, artifact_path:str): ...

    @abstractmethod
    def finish(self): ...

