""" Utility Module. """

from .constants import *


def build_creg_name(name: str, controlled_gate_index: int, transpiled_cx_index: int) -> str:
    qreg_name = "{}_{}_{}_{}_{}".format(PREFIX_INJECTED_CREG, name, controlled_gate_index, "cx", transpiled_cx_index)
    assert bool(PATTERN_CREG_INSTRUMENT.match(qreg_name)) == True
    return qreg_name


def parse_creg_name(qreg_name: str):
    assert bool(PATTERN_CREG_INSTRUMENT.match(qreg_name)) == True
    match = PATTERN_CREG_INSTRUMENT.search(qreg_name)
    return match.groups()


def component_name(name: str, index: int, gate_index: int) -> str:
    component_name = "{}{}{}{}{}".format(name, GATE_NAME_SEPARATOR, index, GATE_INDEX_SEPARATOR, gate_index)
    assert bool(PATTERN_COMPONENT_NAME.match(component_name)) == True
    return component_name
