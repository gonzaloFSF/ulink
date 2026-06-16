import threading
from typing import Any, Union
from ulink.flows.utils import run_flow
from ulink.utils.enums import FlowTypes
from ulink.linkers import EplusLink, IntegrationsLink
from ulink.utils.helpers import always_release_and_lock
from ulink.utils.decorators import if_exception_clear_and_close_linker, raise_linker_status_closed

SEM = threading.Semaphore(value=0)


@raise_linker_status_closed
def send_actions(linker:Union[EplusLink, IntegrationsLink], actions:dict) -> Union[dict,None]:

    linker.actions = actions
    always_release_and_lock(SEM)

@raise_linker_status_closed
@if_exception_clear_and_close_linker(SEM)
def consume(linker:Union[EplusLink, IntegrationsLink], **kargs) -> list:

    records = linker.new_data_list
    linker.flush_data()

    return records

@if_exception_clear_and_close_linker(SEM)
def producer(linker:Union[EplusLink, IntegrationsLink]):
    linker.start()

@if_exception_clear_and_close_linker(SEM)
def consumer(linker:Union[EplusLink, IntegrationsLink], algorithm_class:Any, **kargs):

    SEM.acquire(blocking=True)

    consume_wrapper = lambda: consume(linker)
    send_actions_wrapper = lambda actions: send_actions(linker, actions)

    algorithm = algorithm_class(
        consume=consume_wrapper,
        send_actions=send_actions_wrapper,
        **kargs
    )

    algorithm.run()


def main(*_, algorithm_class:Any, **kargs):

    run_flow(
        flow_type=FlowTypes.INDIRECT_TESTING_ALGORITHM.value, 
        semaphore=SEM, 
        producer=producer, 
        consumer=lambda linker: consumer(linker, algorithm_class, **kargs),
        **kargs
    )