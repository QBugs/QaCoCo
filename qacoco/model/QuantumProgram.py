""" Quantum program class. """

from dataclasses import dataclass
import logging

from .QuantumControlledGate import *

@dataclass
class QuantumProgram:

    def __init__(self, name: str = "root"):
        # TODO: assert that `name` follows the known format
        self._name = name
        self._log = logging.getLogger(__file__)

        self._root: QuantumControlledGate = QuantumControlledGate(name)

    def __str__(self) -> str:
        return(str(self._root))

    def __repr__(self) -> str:
        return(str(self._root))

    def root(self) -> QuantumControlledGate:
        return(self._root)

    def build(self, items):
        self._root.build(items)
