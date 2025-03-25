""" Utility Module. """

from .constants import *

def build_qreg_name(name: str, *ids) -> str:
    qreg_name = PREFIX_INSTRUMENT_GATE + name
    for id in ids:
        qreg_name += '_' + str(id)
    return(qreg_name)
