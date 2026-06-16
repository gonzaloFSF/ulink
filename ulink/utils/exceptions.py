class EplusSimulationError(Exception):
    """This class is to handler exceptions
    """
    message: str = None

    def __init__(self, message: str = 'General Error'):
        
        self.message = message
        
        super().__init__(self.message)

class EplusSimulationHandlerError(Exception):
    """This class is to handler eplus handler errors
    """
    message: str = None

    def __init__(self, eplus_handler_config: dict):
        
        self.message = f"Error loading handler {str(eplus_handler_config)}"
        
        super().__init__(self.message)

class UnexpectedLinkerStatus(Exception):
    """This class is to raise an exception if the linker status is
    unexpecteble
    """
    message: str = None

    def __init__(self):
        
        self.message = f"Unexpected Linker Status"
        
        super().__init__(self.message)

