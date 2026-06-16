import os
import random
import mlflow
from typing import Any, Callable
from ulink.config import SETTINGS
from ulink.services.trackers.tracker import Tracker
from ulink.utils.decorators import retry_action, ensure_mlflow_run


class MlflowTracker(Tracker):
    
    run:Any = None
    experiment_name:str = None
    __experiment_id:str
    __counter:int = 0
    run_id: int = 0
        
    def start_experiment(self, dict_config:dict, flow:Callable, **_):

        self.experiment_name = SETTINGS.EXPERIMENT_NAME
        self.__experiment_id = mlflow.set_experiment(experiment_name=self.experiment_name).experiment_id
        flow(**dict_config)

    def start_run(self): 

        random_id = int(random.random() * 10**20)
        run_name = run_name = f"{self.experiment_name}_{random_id}"
        self.run = mlflow.start_run(experiment_id=self.__experiment_id, run_name=run_name)
        self.run_id = self.run.info.run_id
    
    @ensure_mlflow_run
    @retry_action(number_times=5, wait=10)
    def log_metrics(self, metrics:dict):

        mlflow.log_metrics(metrics, step=self.__counter)
        self.__counter += 1

    @ensure_mlflow_run
    def log_params(self, params:dict):

        mlflow.log_params(params)

    @ensure_mlflow_run
    def log_artifact(self, artifact_path:str):
        
        if os.path.isdir(artifact_path):
            mlflow.log_artifacts(artifact_path)
        else:
            mlflow.log_artifact(artifact_path)

    def finish(self):
        mlflow.end_run()
