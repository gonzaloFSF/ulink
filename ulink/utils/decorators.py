import time
import mlflow
import threading
import traceback
from typing import Any, Callable
from ulink.utils.enums import LinkerStatus
from ulink.utils.exceptions import UnexpectedLinkerStatus


def handler_eplus_exceptions(func: Callable) -> Callable:
    """
    This decorator is to handler the eplus errors
    """

    def decorated(eplus, *args, **kwargs) -> Any:
        try:
            response = func(eplus, *args, **kwargs)
        except Exception as e:
            if eplus.state and eplus.api.exchange.api_data_fully_ready(eplus.state):
                eplus.api.runtime.issue_severe(eplus.state, f"Error")
                eplus.api.runtime.stop_simulation(eplus.state)
            raise e

        return response

    return decorated

def ignore_and_log_exceptions(func: Callable) -> Callable:
    """
    This decorator is to ignore but log the exceptions
    """
    
    def decorated(*args, **kwargs) -> Any:

        response = None
        
        try:

            response = func(*args, **kwargs)
        
        except Exception:

            print(traceback.format_exc())

        return response
    
    return decorated

def log_exceptions(func: Callable) -> Callable:
    """
    This decorator is to log the exceptions
    """
    
    def decorated(*args, **kwargs) -> Any:

        response = None
        
        try:

            response = func(*args, **kwargs)
        
        except Exception as e:

            print(traceback.format_exc())
            raise e

        return response
    
    return decorated

def if_exception_clear_and_close_linker(semaphore:threading.Semaphore): 

    def middleware(func: Callable) -> Callable:
        """
        This decorator is to free the semaphore and close the linker
        """
        
        def decorated(linker, *args, **kwargs) -> Any:

            response = None
            
            try:

                response = func(linker, *args, **kwargs)
            
            except Exception as e:

                print(traceback.format_exc())
                linker.stop()
                semaphore.release()
                raise e

            return response
        
        return decorated
    
    return middleware

def retry_action(number_times:int, wait:int): 

    def middleware(func: Callable) -> Callable:
        """
        This decorator is to is to retry
        """
        
        def decorated(*args, **kwargs) -> Any:

            response = None
            times = number_times

            while times > 0:
                    
                try:

                    response = func(*args, **kwargs)
                    break

                except:
                    
                    print(traceback.format_exc())
                    times -= 1
                    time.sleep(wait)

            return response
        
        return decorated
    
    return middleware

def ensure_mlflow_run(func: Callable) -> Callable:
    """
    This decorator ensures that an MLflow run is active.
    """
    
    def decorated(self, *args, **kwargs) -> Any:

        if mlflow.active_run() is None and self.run_id is not None:

            self.run = mlflow.start_run(run_id=self.run_id)

        return func(self, *args, **kwargs)
    
    return decorated

def raise_linker_status_closed(func: Callable) -> Callable:
    """
    This decorator ensures that the linker status is closed.
    """
    
    def decorated(linker, *args, **kwargs) -> Any:

        if linker.linker_status == LinkerStatus.CLOSE.value:

            raise UnexpectedLinkerStatus()

        return func(linker, *args, **kwargs)
    
    return decorated