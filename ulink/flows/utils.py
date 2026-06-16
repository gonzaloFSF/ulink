import traceback
import threading
from typing import Callable, Union
from ulink.linkers import linkerClass
from ulink.linkers.eplus import EplusLink
from ulink.linkers.integrations import IntegrationsLink
from ulink.services.trackers import tracker
from ulink.utils.helpers import launch_and_join_producer_and_consumer_threads

def run_flow(semaphore:threading.Semaphore, producer:Callable, consumer:Union[Callable,None], **kargs):
    
    exception = None
    tracker.start_run()
    linker:Union[EplusLink, IntegrationsLink] = linkerClass(semaphore=semaphore, **kargs)

    try:

        launch_and_join_producer_and_consumer_threads(
            producer_function=producer,
            consumer_function=consumer,
            producer_args=(linker,),
            consumer_args=(linker,)
        )

    except Exception as e:
        
        exception = e
        print(traceback.format_exc())

    if exception:
        raise exception
    else:
        tracker.finish()