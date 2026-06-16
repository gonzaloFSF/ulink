import time
import threading
from ulink.linkers.linker import Linker
from ulink.services import IntegrationsService
from ulink.utils.enums import LinkerStatus


SECS_MIN = 60
DEFAULT_MINUTES_BY_STEP = 15
class IntegrationsLink(Linker):

    def __init__(
            self,
            semaphore:threading.Semaphore,
            total_steps:int,
            execution_interval:int,
            step_total_minutes:int = DEFAULT_MINUTES_BY_STEP,
            **kargs
        ):

        self.semaphore = semaphore
        self.total_steps = total_steps
        self.execution_interval = execution_interval
        self.step_total_minutes = step_total_minutes
        self.new_data_list = list()
        self.linker_status = LinkerStatus.CLOSE.value
        self.step_count = 0
        self.actions = None
        self.service = IntegrationsService(**kargs)

    def start(self):

        super().start()

        while self.step_count < self.total_steps:


            entry = self.service.get_new_entry()
            self.new_data_list.append(entry)

            self.step_count += 1

            if self.check_new_data_collection():
                self.set_new_action()
                entry.update(self.actions)

            time.sleep(self.step_total_minutes * SECS_MIN)

        self.stop()
