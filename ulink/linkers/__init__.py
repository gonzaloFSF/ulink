"""This module have all the flows"""
from typing import Union
from ulink.config import SETTINGS
from ulink.utils.enums import LinkerTypes
from .eplus import EplusLink
from .integrations import IntegrationsLink


def __get_linker()-> Union[EplusLink, IntegrationsLink]:

    linker = None

    if SETTINGS.LINKER_TYPE == LinkerTypes.EPLUS.value:
        linker = EplusLink
    
    if SETTINGS.LINKER_TYPE == LinkerTypes.INTEGRATIONS.value:
        linker = IntegrationsLink

    return linker


linkerClass:Union[EplusLink, IntegrationsLink] = __get_linker()
