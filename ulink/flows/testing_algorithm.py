import threading
from typing import Any, Union
from ulink.flows.utils import run_flow
from ulink.services.algorithm import Algorithm
from ulink.linkers import EplusLink, IntegrationsLink
from ulink.utils.helpers import always_release_and_lock
from ulink.utils.decorators import if_exception_clear_and_close_linker
from ulink.utils.enums import FlowTypes, LinkerStatus, AlgorithmCallModes


SEM = threading.Semaphore(value=0)

def send_to_algorithm(records:list, algorithm:Algorithm) -> Union[dict,None]:

    actions = algorithm.get_actions(records)

    return actions

@if_exception_clear_and_close_linker(SEM)
def producer(linker:Union[EplusLink, IntegrationsLink]):
    linker.start()

@if_exception_clear_and_close_linker(SEM)
def consumer(linker:Union[EplusLink, IntegrationsLink], algorithm_classes:list, call_mode:str=AlgorithmCallModes.PARALLEL.value, **kargs):

    algorithm = Algorithm(algorithm_classes, call_mode=call_mode, **kargs)

    # Wait to the first collected data
    SEM.acquire(blocking=True)

    while linker.linker_status == LinkerStatus.OPEN.value:

        records = linker.new_data_list
        linker.actions = send_to_algorithm(records, algorithm)
        linker.flush_data()
        always_release_and_lock(SEM)


def main(*_, algorithm_classes:list, **kargs):


    run_flow(
        flow_type=FlowTypes.TESTING_ALGORITHM.value, 
        semaphore=SEM, 
        producer=producer, 
        consumer=lambda linker: consumer(linker, algorithm_classes, **kargs), 
        **kargs
    )