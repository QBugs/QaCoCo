""" Utility Module. """

from .constants import *

def build_qreg_name(name: str, index: int, qubit_index: int) -> str:
    qreg_name = "{}{}_{}_{}".format(PREFIX_INSTRUMENT_GATE, name, index, qubit_index)
    assert bool(PATTERN_INSTRUMENT_GATE.match(qreg_name)) == True
    return(qreg_name)

def parse_qreg_name(qreg_name: str):
    assert bool(PATTERN_INSTRUMENT_GATE.match(qreg_name)) == True
    match = PATTERN_INSTRUMENT_GATE.search(qreg_name)
    return(match.groups())

def component_name(name: str, index: int, gate_index: int) -> str:
    component_name = "{}{}{}{}{}".format(name, GATE_NAME_SEPARATOR, index, GATE_INDEX_SEPARATOR, gate_index)
    assert bool(PATTERN_COMPONENT_NAME.match(component_name)) == True
    return(component_name)

def slice(matrix, x: int, y: int):
    if x == y:
        return [[row[x]] for row in matrix]
    start, end = sorted((x, y))
    return([row[start:end+1] for row in matrix])

def mask_after_first_zero(lst: list) -> list:
    masked = []
    found_zero = False
    for val in lst:
        if found_zero:
            masked.append('?')
        else:
            masked.append(val)
            if val == 0:
                found_zero = True
    return(masked)
