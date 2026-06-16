from ulink.utils.enums import AlgorithmCallModes

class Algorithm():
    
    def __init__(self, algorithm_classes:list, call_mode:str=AlgorithmCallModes.PARALLEL.value, **kargs):

        self.call_mode = call_mode
        self.algorithms = [algorithm_class(**kargs) for algorithm_class in algorithm_classes]

    def __get_actions_parallel(self, records:list) -> dict:

        actions = {}

        for algorithm in self.algorithms:
            actions.update(
                algorithm.get_actions(records)
            )

        return actions
        

    def __get_actions_serial(self, records:list) -> dict:

        actions = records

        for algorithm in self.algorithms:
            actions = algorithm.get_actions(actions)

        return  actions

    def get_actions(self, records:list) -> dict:
        
        actions = None

        if self.call_mode == AlgorithmCallModes.PARALLEL.value:
            actions = self.__get_actions_parallel(records)
        else:
            actions = self.__get_actions_serial(records)

        
        return actions
