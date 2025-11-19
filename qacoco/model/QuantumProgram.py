""" Quantum program class. """

from dataclasses import dataclass
import logging

from .QuantumControlledGate import *

@dataclass
class QuantumProgram:

    def __init__(self, name: str = "root"):
        self._name = name
        self._log = logging.getLogger(__file__)

        self._root: QuantumControlledGate = QuantumControlledGate(name)

    def __str__(self) -> str:
        return(str(self._root))

    def __repr__(self) -> str:
        return(str(self._root))

    def __eq__(self, other) -> bool:
        if isinstance(other, QuantumProgram):
            return(self._name == other._name and self._root == other._root)
        return(False)

    def root(self) -> QuantumControlledGate:
        return(self._root)

    def build(self, items):
        self._root.build(items)
