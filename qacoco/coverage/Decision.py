""" Decision coverage class. """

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
        pass
