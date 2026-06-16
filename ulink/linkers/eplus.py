import threading
import pandas as pd
from typing import Any, List, Union
from ulink.linkers.linker import Linker
from ulink.services import EplusService
from ulink.utils.enums import LinkerStatus

class EplusLink(Linker):

    def __init__(
            self, 
            semaphore:threading.Semaphore,  
            execution_interval:int, 
            **kargs
        ) -> None:
        
        self.service = EplusService(
            self.__start_call_back,
            self.__step_call_back,
            self.__end_call_back,
            **kargs
        )

        self.semaphore = semaphore
        self.execution_interval = execution_interval
        self.new_data_list = list()
        self.linker_status = LinkerStatus.CLOSE.value
        self.step_count = 0
        self.actions = None

    def __start_call_back(self, state:Any):
        self.service.load_handlers(state)
    

    def __step_call_back(self, state:Any):

        entry = self.service.get_new_entry(state)
        self.new_data_list.append(entry)

        self.step_count += 1

        if self.check_new_data_collection():
            self.set_new_action(state)
            entry.update(self.actions)

    def __end_call_back(self):
        self.stop()

    
    
