import random
from typing import Any, Callable
import wandb, multiprocessing
from ulink.config import SETTINGS
from ulink.services.trackers.tracker import Tracker


NUMBER_OF_PROCESS = int(SETTINGS.NUMBER_OF_PROCESS)

class WandbTracker(Tracker):

    run:Any = None
    experiment_name:str = None
    __counter:int = 0 

    def __get_launch_function(self, dict_config:dict, flow:Callable, tunning:bool):
        
        launch_function = None

        if tunning:

            launch_function = lambda: wandb.agent(
                        sweep_id=SETTINGS.SWEEP_ID, 
                        entity=SETTINGS.ENTITY,
                        project=SETTINGS.PROJECT_NAME, 
                        count=int(SETTINGS.MAX_RUNS), 
                        function=lambda: flow(**dict_config)
            )

        else:

            launch_function = lambda: flow(**dict_config)

        
        return launch_function

    def __launch_agents(self, dict_config:dict, flow:Callable, tunning:bool=True, **_):
        
        number_of_process = NUMBER_OF_PROCESS
        list_process = []

        print("Number of parallel processes:", NUMBER_OF_PROCESS)

        while number_of_process > 0:
            process = multiprocessing.Process(
                target=(
                    self.__get_launch_function(dict_config, flow, tunning)
                )
            )
            process.start()
            list_process.append(process)
            number_of_process -= 1


        for wait_process in list_process:
            wait_process.join()

    def __get_artifact(self, folder:str) -> wandb.Artifact:
        
        
        artifact_name = f"experiment_sweep_{SETTINGS.SWEEP_ID}" if SETTINGS.get("SWEEP_ID") else f"run_{str(random.randint(1,100000))}"
        artifact = wandb.Artifact(name=artifact_name, type="training")
        artifact.add_dir(folder)

        return artifact

    def __init_wandb(self):
        # Get wandb init params (you have to specify your own project and entity)
        wandb_params = {
            "project": SETTINGS.PROJECT_NAME,
            "entity": SETTINGS.ENTITY
        }
        # Init wandb entry
        self.run = wandb.init(
            name=self.experiment_name + '_' + wandb.util.generate_id(),
            **wandb_params
        )
        
        
    def start_experiment(self, dict_config:dict, flow:Callable, **kwargs):

        self.experiment_name = SETTINGS.EXPERIMENT_NAME
        self.__launch_agents(dict_config, flow, **kwargs)

        
    def start_run(self): 
        self.__init_wandb()

    def log_metrics(self, metrics:dict):

        wandb.log(metrics, step=self.__counter)
        self.__counter += 1

    def log_params(self, params:dict):

        wandb.run.summary.update(params)

    def log_artifact(self, artifact_path:str):
         
        artifact = self.__get_artifact(artifact_path)
        wandb.log_artifact(artifact)

    def finish(self):
        self.run.finish()
