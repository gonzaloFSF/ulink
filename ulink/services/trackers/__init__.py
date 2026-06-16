"""This module have all the trackers"""

from ulink.config import SETTINGS
from ulink.utils.enums import  TrackerTypes
from .local_tracker import LocalTracker
from .mlflow_tracker import MlflowTracker
from .wandb_tracker import WandbTracker


def __get_tracker():

    tracker = None

    if SETTINGS.TRACKER_TYPE == TrackerTypes.WANDB.value:
        tracker = WandbTracker()
    
    if SETTINGS.TRACKER_TYPE == TrackerTypes.MLFLOW.value:
        tracker = MlflowTracker()

    if SETTINGS.TRACKER_TYPE == TrackerTypes.LOCAL.value:
        tracker = LocalTracker()

    return tracker


tracker = __get_tracker()