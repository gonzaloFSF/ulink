import threading
from typing import Callable, Union
import threading, tempfile, random, time

SEM = threading.Semaphore(value=1)


def get_temporal_path_and_folder(prefix:str,extension:str):
    
    random_id = random.randint(0,1000000)
    tempfolder = tempfile.mkdtemp()
    dts_data_path = f"{tempfolder}/{prefix}_{random_id}.{extension}"

    return tempfolder, dts_data_path

def launch_and_join_producer_and_consumer_threads(
        producer_function:Callable,
        consumer_function:Union[Callable,None],
        producer_args:tuple,
        consumer_args:tuple
    ):
    
    producer_thread = threading.Thread(target=producer_function, args=producer_args)
    producer_thread.start()
    
    if consumer_function:
        consumer_thread = threading.Thread(target=consumer_function, args=consumer_args)
        consumer_thread.start()
        consumer_thread.join()

    producer_thread.join()


def always_release_and_lock(sem:threading.Semaphore, timeout:float=None):
    
    SEM.acquire(blocking=True)

    if sem._value == 0:
        sem.release()

    while sem._value != 0:
        time.sleep(0.000001)

    SEM.release()
    
    sem.acquire(timeout=timeout)
