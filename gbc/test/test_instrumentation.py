import os
import pathlib
import filecmp
import tempfile
import pytest
from qiskit import transpile
from qiskit.circuit.library import *

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS, dumps
from qiskit_aer import AerSimulator

from ..commands import GateInstrumentation

TEST_SCRIPT_DIR: str = pathlib.Path(__file__).parent.resolve()

gates_instrumentable = [
    CXGate().name,
    CYGate().name,
    CZGate().name,
    CHGate().name,
    CRZGate(0).name,
    CRXGate(0).name,
    CRYGate(0).name,
    CPhaseGate(0).name,
    CUGate(0, 0, 0, 0).name,
    CU1Gate(0).name,
    CU3Gate(0, 0, 0).name,
    CCXGate().name,
    C3SXGate().name,
    CCZGate().name,
    CSGate().name,
    CSdgGate().name,
    CSXGate().name,
    DCXGate().name,
    RC3XGate().name,
    CSwapGate().name,
    RCCXGate().name,
    ECRGate().name,
    CXGate().name
]

def aux(gate: GateInstrumentation, input: str, expected_output: str) -> None:
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load and transpile program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', input),
                  custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        gate.apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)
        print(dumps(qc))

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path,  # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', expected_output)  # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)


def test_cx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cx.qasm', 'example-instrumented-by-cx.qasm')


def test_cp_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cp.qasm', 'example-instrumented-by-cp.qasm')


def test_cy_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cy.qasm', 'example-instrumented-by-cy.qasm')


def test_cz_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cz.qasm', 'example-instrumented-by-cz.qasm')


def test_ch_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-ch.qasm', 'example-instrumented-by-ch.qasm')


def test_crx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-crx.qasm', 'example-instrumented-by-crx.qasm')


def test_cry_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cry.qasm', 'example-instrumented-by-cry.qasm')


def test_crz_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-crz.qasm', 'example-instrumented-by-crz.qasm')


def test_cu1_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cu1.qasm', 'example-instrumented-by-cu1.qasm')


def test_ccx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.qasm')


def test_rccx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-rccx.qasm', 'example-instrumented-by-rccx.qasm')


def test_cswap_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cswap.qasm', 'example-instrumented-by-cswap.qasm')


def test_cu_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cu.qasm', 'example-instrumented-by-cu.qasm')


def test_cu3_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cu3.qasm', 'example-instrumented-by-cu3.qasm')


def test_cx_ccx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cx-ccx.qasm', 'example-instrumented-by-cx-ccx.qasm')


def test_rcccx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-rcccx.qasm', 'example-instrumented-by-rcccx.qasm')


def test_cs_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cs.qasm', 'example-instrumented-by-cs.qasm')


def test_dcx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-dcx.qasm', 'example-instrumented-by-dcx.qasm')


def test_ccz_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-ccz.qasm', 'example-instrumented-by-ccz.qasm')


def test_ecr_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-ecr.qasm', 'example-instrumented-by-ecr.qasm')


def test_csdg_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-csdg.qasm', 'example-instrumented-by-csdg.qasm')


def test_csx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-csx.qasm', 'example-instrumented-by-csx.qasm')


def test_c3sx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-c3sx.qasm', 'example-instrumented-by-c3sx.qasm')
