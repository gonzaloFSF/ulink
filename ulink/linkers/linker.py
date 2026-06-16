import threading
import pandas as pd
from typing import List, Union
from ulink.services import EplusService
from ulink.services import IntegrationsService
from ulink.utils.enums import LinkerStatus
from ulink.utils.exceptions import UnexpectedLinkerStatus
from ulink.utils.helpers import always_release_and_lock

class Linker():

    semaphore: threading.Semaphore
    linker_status: str
    service: Union[EplusService, IntegrationsService]
    new_data_list: List[dict]
    actions: Union[dict,None]
    execution_interval: Union[int,None]
    step_count: Union[int,None]

    def flush_data(self):
        self.new_data_list = list()
    
    def start(self):
        self.linker_status = LinkerStatus.OPEN.value
        self.service.start()
 
    def stop(self):
        self.linker_status = LinkerStatus.CLOSE.value
        self.semaphore.release()

    def check_linker_status(self):

        if self.linker_status == LinkerStatus.CLOSE.value:
            raise UnexpectedLinkerStatus()

    def check_new_data_collection(self):
        
        if self.execution_interval == -1:
            return False
        
        return self.step_count % self.execution_interval == 0

    def set_new_action(self, *args, **kargs):
        
        always_release_and_lock(self.semaphore)
        self.check_linker_status()
        self.service.set_actions(self.actions, *args, **kargs)
