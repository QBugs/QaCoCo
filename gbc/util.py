""" Utility Module. """

from .constants import *

def build_qreg_name(name: str, index: int, qubit_index: int) -> str:
    qreg_name = PREFIX_INSTRUMENT_GATE + name
    qreg_name += '_' + str(index)
    qreg_name += '_' + str(qubit_index)
    assert bool(PATTERN_INSTRUMENT_GATE.match(qreg_name)) == True
    return(qreg_name)
