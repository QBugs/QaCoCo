""" Quantum Controlled Gate class. """

from __future__ import annotations
from dataclasses import dataclass, field
import logging
import re
import numpy as np

@dataclass
class QuantumControlledGate:

    # A quantum controlled gate has as many expectation values as its number of control qubits
    _expectation_values: dict[str, float] = field(default_factory=dict) # Expectation values computed by [Qiskit Aer's save_expectation_value](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.library.save_expectation_value.html)

    # For each expectation value there are two probability values
    # the expectation value and its correspondent probabilities
    _probability_values: dict[str, float] = field(default_factory=dict) # Probability values computed by [Qiskit Aer's save_probabilities](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.library.save_probabilities.html)

    # A quantum controlled gate might be composed by several quantum controlled gate,
    # e.g., the quantum controlled gate `cswap` is composed by seven `cx` gates, which
    # is also a quantum controlled gate
    _children: dict[str, QuantumControlledGate] = field(default_factory=dict)

    def __init__(self, name: str = "root"):
        self._name = name
        self._log = logging.getLogger(__file__)

        self._expectation_values = dict()
        self._probability_values = dict()
        self._children = dict()

    def __to_string__(self, prefix: str = "", is_last: bool = True):
        # Determine connector
        connector = "└─ " if is_last else "├─ "
        lines = [f"{prefix}{connector}{self._name} :: {str(dict(sorted(self._expectation_values.items(), key=lambda item: item[0])))} :: {str(dict(sorted(self._probability_values.items(), key=lambda item: item[0])))}"]

        # Prepare prefix for children
        child_prefix = prefix + ("   " if is_last else "│  ")

        # Iterate through children
        items = list(self._children.values())
        for i, child in enumerate(items):
            last = (i == len(items) - 1)
            lines.extend(child.__to_string__(child_prefix, last))

        return(lines)

    def __str__(self) -> str:
        # Root should not have a connector; print name alone
        lines = [self._name]
        items = sorted(list(self._children.values()))
        for i, child in enumerate(items):
            last = (i == len(items) - 1)
            lines.extend(child.__to_string__("", last))
        return "\n".join(lines)

    def __repr__(self) -> str:
        return(self._name)

    def __eq__(self, other) -> boolean:
        if isinstance(other, QuantumControlledGate):
            return(self._name == other._name and self._expectation_values == other._expectation_values and self._probability_values == other._probability_values and self._children == other._children)
        return(False)

    def __lt__(self, other) -> boolean:
        a = int(self._name.split('_')[1])
        b = int(other._name.split('_')[1])
        return(a < b)

    def expectation_values(self) -> dict[str, float]:
        return(self._expectation_values)

    def add_expectation_value(self, value, id: str = "1") -> None:
        if np.isclose(value, 1.0):
            self._expectation_values[id] = +1.0
        elif np.isclose(value, -1.0):
            self._expectation_values[id] = -1.0
        elif np.isclose(value, 0.0):
            self._expectation_values[id] =  0.0
        else:
            self._expectation_values[id] = value
        assert -1.0 <= self._expectation_values[id] <= +1.0

    def probability_values(self) -> dict[str, float]:
        return(self._probability_values)

    def add_probability_values(self, values, id: str = "1") -> None:
        assert len(values) == 2

        p1 = values[0]
        if np.isclose(p1, +1.0):
            p1 = +1.0
        elif np.isclose(p1, 0.0):
            p1 =  0.0
        else:
            p1 = round(p1, 12)
        p2 = values[1]
        if np.isclose(p2, +1.0):
            p2 = +1.0
        elif np.isclose(p2, 0.0):
            p2 =  0.0
        else:
            p2 = round(p2, 12)

        # Make sure `values` is normalized, i.e., sums up to 1.0
        arr = np.array([p1, p2])
        normalized = arr / arr.sum()
        assert arr.sum() == 1.0
        self._probability_values[id] = normalized

    def children(self) -> dict[str, QuantumControlledGate]:
        return(self._children)

    def build(self, items):
        # ('counts', {'0x0': 10})
        # ('cswap_2_cx_7_value', 0.9999999999999998)
        # ('cswap_2_cx_6_value', 2.7755575615628914e-17)
        # ('cswap_2_cx_5_value', 2.7755575615628914e-17)
        # ('cswap_2_cx_4_value', 2.7755575615628914e-17)
        # ('cswap_2_cx_3_value', 0.9999999999999998)
        # ('cswap_2_cx_2_value', -6.763438352148367e-33)
        # ('cswap_2_cx_1_value', 2.220446049250313e-16)
        # ('cswap_2_value_1', -4.930380657631324e-32)
        # ('cswap_2_probability_1', array([0.5, 0.5]))
        # ('cswap_2_cx_7_probability', array([1.00000000e+00, 2.11415878e-31]))
        # ('cswap_2_cx_5_probability', array([0.5, 0.5]))
        # ('cswap_2_cx_6_probability', array([0.5, 0.5]))
        # ('cswap_2_cx_1_probability', array([0.5, 0.5]))
        # ('cswap_2_cx_4_probability', array([0.5, 0.5]))
        # ('cswap_2_cx_3_probability', array([1.00000000e+00, 1.60753511e-32]))
        # ('cswap_2_cx_2_probability', array([0.5, 0.5]))
        # ...

        re_root_cgate = re.compile('^(.*[0-9]+.*)_(?:value|probability)_([0-9]+)$')
        re_root_cgate_expectation_value = re.compile('^.*[0-9]+.*_value_[0-9]+$')
        re_root_cgate_probability_value = re.compile('^.*[0-9]+.*_probability_[0-9]+$')

        re_child_cgate = re.compile('^(.*[0-9]+.*)_(cx_[0-9]+)_(?:value|probability)$')
        re_child_cgate_expectation_value = re.compile('^.*[0-9]+.*_cx_[0-9]+_value$')
        re_child_cgate_probability_value = re.compile('^.*[0-9]+.*_cx_[0-9]+_probability$')

        for item in items:
            clabel = item[0]
            cdata  = item[1]

            if clabel == 'counts':
                continue

            if bool(re_root_cgate.match(clabel)) == True:
                # Find quantum controlled gate, if any
                cname: str = re_root_cgate.match(clabel).groups()[0]
                cgate: QuantumControlledGate = self._children.setdefault(cname, QuantumControlledGate(cname))

                # Set its expectation_value / probability value
                id: str = re_root_cgate.match(clabel).groups()[1]
                if bool(re_root_cgate_expectation_value.match(clabel)) == True:
                    cgate.add_expectation_value(cdata, id)
                elif bool(re_root_cgate_probability_value.match(clabel)) == True:
                    cgate.add_probability_values(cdata, id)

            elif bool(re_child_cgate.match(clabel)) == True:
                # Find parent quantum controlled gate, if any
                parent_cname: str = re_child_cgate.match(clabel).groups()[0]
                parent_cgate: QuantumControlledGate = self._children.setdefault(parent_cname, QuantumControlledGate(parent_cname))

                # Create child quantum controlled gate
                child_cname: str = re_child_cgate.match(clabel).groups()[1]
                child_cgate: QuantumControlledGate = parent_cgate._children.setdefault(child_cname, QuantumControlledGate(child_cname))

                # Set child's expectation_value / probability value
                if bool(re_child_cgate_expectation_value.match(clabel)) == True:
                    child_cgate.add_expectation_value(cdata)
                elif bool(re_child_cgate_probability_value.match(clabel)) == True:
                    child_cgate.add_probability_values(cdata)

            else:
                raise Exception(f"'{clabel}' does not match any expected label")
