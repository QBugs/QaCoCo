""" ICoverage interface. """

import logging
from ..model import *

class ICoverage:

    def __init__(self):
        self._log = logging.getLogger(__file__)

    def coverage(self, qp: QuantumProgram) -> (float, float, float):
        raise Exception('Not implemented')

    def jain_index(self, qp: QuantumProgram) -> float:
        raise Exception('Not implemented')
