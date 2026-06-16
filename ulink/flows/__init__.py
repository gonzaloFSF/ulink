"""This module have all the flows"""

from ulink.config import SETTINGS
from ulink.utils.enums import FlowTypes
from .testing_algorithm import main as testing_algorithm_main
from .indirect_testing_algorithm import main as indirect_testing_algorithm_main


def __get_flow():

    flow = None

    if SETTINGS.FLOW_TYPE == FlowTypes.TESTING_ALGORITHM.value:
        flow = testing_algorithm_main

    if SETTINGS.FLOW_TYPE == FlowTypes.INDIRECT_TESTING_ALGORITHM.value:
        flow = indirect_testing_algorithm_main

    return flow


flow = __get_flow()