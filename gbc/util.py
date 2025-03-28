""" Utility Module. """

from .constants import *


def build_qreg_name(name: str, index: int, qubit_index: int) -> str:
    qreg_name = "{}{}_{}_{}".format(PREFIX_INSTRUMENT_GATE, name, index, qubit_index)
    assert bool(PATTERN_INSTRUMENT_GATE.match(qreg_name)) == True
    return (qreg_name)


def parse_qreg_name(qreg_name: str):
    assert bool(PATTERN_INSTRUMENT_GATE.match(qreg_name)) == True
    match = PATTERN_INSTRUMENT_GATE.search(qreg_name)
    return (match.groups())


def component_name(name: str, index: int, gate_index: int) -> str:
    component_name = "{}{}{}{}{}".format(name, GATE_NAME_SEPARATOR, index, GATE_INDEX_SEPARATOR, gate_index)
    assert bool(PATTERN_COMPONENT_NAME.match(component_name)) == True
    return (component_name)


def count_slices(gates_indexes: list) -> list:
    slice_count = 0
    gates_slices = []
    same_slice = False
    for gate_index in gates_indexes:
        if gate_index == '0':
            if same_slice:
                gates_slices.append(slice_count)
            slice_count = 1
            same_slice = True
        elif same_slice:
            slice_count += 1
    gates_slices.append(slice_count)
    return gates_slices


def count_exercised_branches(matrix: list, gates_slices: list) -> list:
    sum_matrix = []
    for row in matrix:
        row_result = []
        index = 0
        for slice_size in gates_slices:
            slice_row = row[index:index + slice_size]
            row_result.append(sum(slice_row))
            index += slice_size
        sum_matrix.append(row_result)
    sum_matrix_transpose = list(map(list, zip(*sum_matrix)))
    unique_counts = [len(set(col)) for col in sum_matrix_transpose]
    return unique_counts
