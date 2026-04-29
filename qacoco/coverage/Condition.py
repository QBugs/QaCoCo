""" Condition coverage class. """

import numpy as np

from .ICoverage import *
from ..model import *

class Condition(ICoverage):

    def __init__(self):
        super().__init__()

    def coverage(self, qp: QuantumProgram) -> (float, float, float):
        cgates = qp.root().children()

        numerator = 0
        denominator = 0

        for _, cgate in cgates.items():
            cxgates = cgate.children()
            denominator += len(cxgates)

            for _, cxgate in cxgates.items():
                value = cxgate.expectation_values().values()
                assert len(value) == 1
                value = list(value)[0]

                if value == -1.0:
                    cx_true  = 1
                    cx_false = 0
                elif value == +1.0:
                    cx_true  = 0
                    cx_false = 1
                else:
                    cx_true  = 1
                    cx_false = 1
                numerator += (cx_true + cx_false)

        denominator *= 2
        self._log.debug("Values for Condition Coverage:")
        self._log.debug(f"numerator: {numerator}")
        self._log.debug(f"denominator: {denominator}")
        cov = (numerator / denominator)
        self._log.debug(f"cov: {cov}")
        assert 0.0 <= cov <= 1.0
        return(numerator, denominator, cov)

    def jain_index(self, qp: QuantumProgram) -> float:
        cgates = qp.root().children()

        numerator = 0
        denominator = 0
        number_of_cx_gates = 0

        for _, cgate in cgates.items():
            cxgates = cgate.children()
            number_of_cx_gates += len(cxgates)

            for _, cxgate in cxgates.items():
                values = list(cxgate.probability_values().values())[0]

                cx_ptrue  = values[0]
                cx_pfalse = values[1]
                numerator += (cx_ptrue + cx_pfalse)

                denominator += ((cx_ptrue ** 2) + (cx_pfalse ** 2))

        numerator = numerator ** 2
        denominator *= 2 * number_of_cx_gates

        self._log.debug("Values for Condition Coverage Jain index:")
        self._log.debug(f"numerator: {numerator}")
        self._log.debug(f"denominator: {denominator}")

        jain = (numerator / denominator)
        jain = 1.0 if np.isclose(jain, +1.0) else jain
        self._log.debug(f"jain: {jain}")
        assert 0.0 <= jain <= 1.0
        return(jain)
