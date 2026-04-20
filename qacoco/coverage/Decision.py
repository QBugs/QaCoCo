""" Decision coverage class. """

import numpy as np

from .ICoverage import *
from ..model import *

class Decision(ICoverage):

    def __init__(self):
        super().__init__()

    def coverage(self, qp: QuantumProgram) -> (float, float, float):
        cgates = qp.root().children()

        numerator = 0
        denominator = 2  * len(cgates)

        for _, cgate in cgates.items():
            values = cgate.expectation_values().values()
            if all(v == -1.0 for v in values):
                g_true  = 1
                g_false = 0
            elif any(v == +1.0 for v in values):
                g_true  = 0
                g_false = 1
            else:
                g_true  = 1
                g_false = 1
            numerator += (g_true + g_false)

        self._log.debug("Values for Decision Coverage:")
        self._log.debug(f"numerator: {numerator}")
        self._log.debug(f"denominator: {denominator}")

        cov = (numerator / denominator)
        self._log.debug(f"coverage: {cov}")
        assert 0.0 <= cov <= 1.0
        return(numerator, denominator, cov)

    def jain_index(self, qp: QuantumControlledGate) -> float:
        cgates = qp.root().children()

        numerator = 0
        denominator = 0

        for _, cgate in cgates.items():
            values = cgate.probability_values().values()
            numerator += len(values)

            g_ptrue = 0
            g_pfalse = 0
            for value in values:
                g_ptrue  += value[0]
                g_pfalse += value[1]

            denominator += (g_ptrue ** 2) + (g_pfalse ** 2)

        numerator = numerator ** 2
        denominator *= 2 * len(cgates)

        self._log.debug("Values for Decision Coverage Jain index:")
        self._log.debug(f"numerator: {numerator}")
        self._log.debug(f"denominator: {denominator}")

        jain = (numerator / denominator)
        jain = 1.0 if np.isclose(jain, +1.0) else jain
        self._log.debug(f"jain: {jain}")
        assert 0.0 <= jain <= 1.0
        return(jain)
