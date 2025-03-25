""" Utility Module. """

from .constants import *

def build_qreg_name(name: str, index: int, gate_index: int) -> str:
    qreg_name = PREFIX_INSTRUMENT_GATE + name
    qreg_name += '_' + str(index)
    qreg_name += '_' + str(gate_index)
    assert bool(PATTERN_INSTRUMENT_GATE.match(qreg_name)) == True
    return(qreg_name)
