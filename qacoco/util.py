""" Utility Module. """

from .constants import *

def build_gate_value_label(name: str, controlled_gate_index: int, index: int) -> str:
    value_label = "{}_{}_value_{}".format(name, controlled_gate_index, index)
    return(value_label)

def build_cx_value_label(name: str, controlled_gate_index: int, transpiled_cx_index: int) -> str:
    value_label = "{}_{}_cx_{}_value".format(name, controlled_gate_index, transpiled_cx_index)
    return(value_label)

def build_gate_probability_label(name: str, controlled_gate_index: int, index: int) -> str:
    probability_label = "{}_{}_probability_{}".format(name, controlled_gate_index, index)
    return(probability_label)

def build_cx_probability_label(name: str, controlled_gate_index: int, transpiled_cx_index: int) -> str:
    probability_label = "{}_{}_cx_{}_probability".format(name, controlled_gate_index, transpiled_cx_index)
    return(probability_label)

def parse_creg_name(qreg_name: str):
    assert bool(PATTERN_CREG_INSTRUMENT.match(qreg_name)) == True
    match = PATTERN_CREG_INSTRUMENT.search(qreg_name)
    return match.groups()

def component_name(name: str, index: int, cxindex: int) -> str:
    component_name = "{}{}{}{}{}".format(name, GATE_NAME_SEPARATOR, index, GATE_INDEX_SEPARATOR, cxindex)
    assert bool(PATTERN_COMPONENT_NAME.match(component_name)) == True
    return component_name
