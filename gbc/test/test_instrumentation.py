import os
import pathlib
import filecmp
import tempfile
import pytest
from qiskit import transpile

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS, dumps
from qiskit_aer import AerSimulator

from ..commands import GateInstrumentation

TEST_SCRIPT_DIR: str = pathlib.Path(__file__).parent.resolve()

def aux(gate: GateInstrumentation, input: str, expected_output: str) -> None:
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load and transpile program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', input), custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
        qc = transpile(qc, backend=AerSimulator(seed_simulator=0), basis_gates=['u1', 'u2', 'u3', 'cx', 'id'], seed_transpiler=0, optimization_level=3)

        # Instrument it
        gate.apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)
        print(dumps(qc))

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path, # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', expected_output) # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)

# Python
def test_cx_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cx.qasm', 'example-instrumented-by-cx-transpile.qasm')

def test_cp_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cp.qasm', 'example-instrumented-by-cp-transpile.qasm')

def test_cy_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cy.qasm', 'example-instrumented-by-cy-transpile.qasm')

def test_cz_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cz.qasm', 'example-instrumented-by-cz-transpile.qasm')

def test_ch_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-ch.qasm', 'example-instrumented-by-ch-transpile.qasm')

def test_crx_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-crx.qasm', 'example-instrumented-by-crx-transpile.qasm')

def test_cry_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cry.qasm', 'example-instrumented-by-cry-transpile.qasm')

def test_crz_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-crz.qasm', 'example-instrumented-by-crz-transpile.qasm')

def test_cu1_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cu1.qasm', 'example-instrumented-by-cu1-transpile.qasm')

def test_ccx_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx-transpile.qasm')

def test_rccx_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-rccx.qasm', 'example-instrumented-by-rccx-transpile.qasm')

def test_cswap_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cswap.qasm', 'example-instrumented-by-cswap-transpile.qasm')

def test_cu_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cu.qasm', 'example-instrumented-by-cu-transpile.qasm')

def test_cu3_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cu3.qasm', 'example-instrumented-by-cu3-transpile.qasm')

def test_cx_ccx_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cx-ccx.qasm', 'example-instrumented-by-cx-ccx-transpile.qasm')

def test_rcccx_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-rcccx.qasm', 'example-instrumented-by-rcccx-transpile.qasm')

def test_cs_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cs.qasm', 'example-instrumented-by-cs-transpile.qasm')

def test_dcx_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-dcx.qasm', 'example-instrumented-by-dcx-transpile.qasm')

def test_ccz_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-ccz.qasm', 'example-instrumented-by-ccz-transpile.qasm')

def test_ecr_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-ecr.qasm', 'example-instrumented-by-ecr-transpile.qasm')

def test_csdg_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-csdg.qasm', 'example-instrumented-by-csdg-transpile.qasm')

def test_csx_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-csx.qasm', 'example-instrumented-by-csx-transpile.qasm')

def test_c3sx_instrumentation_transpile():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-c3sx.qasm', 'example-instrumented-by-c3sx-transpile.qasm')

# def test_cx_instrumentation():
#     aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cx.qasm', 'example-instrumented-by-cx.qasm')
#
# def test_cp_instrumentation():
#     aux(GateInstrumentation(['cp']), 'example-to-be-instrumented-by-cp.qasm', 'example-instrumented-by-cp.qasm')
#
# def test_cy_instrumentation():
#     aux(GateInstrumentation(['cy']), 'example-to-be-instrumented-by-cy.qasm', 'example-instrumented-by-cy.qasm')
#
# def test_cz_instrumentation():
#     aux(GateInstrumentation(['cz']), 'example-to-be-instrumented-by-cz.qasm', 'example-instrumented-by-cz.qasm')
#
# def test_ch_instrumentation():
#     aux(GateInstrumentation(['ch']), 'example-to-be-instrumented-by-ch.qasm', 'example-instrumented-by-ch.qasm')
#
# def test_crx_instrumentation():
#     aux(GateInstrumentation(['crx']), 'example-to-be-instrumented-by-crx.qasm', 'example-instrumented-by-crx.qasm')
#
# def test_cry_instrumentation():
#     aux(GateInstrumentation(['cry']), 'example-to-be-instrumented-by-cry.qasm', 'example-instrumented-by-cry.qasm')
#
# def test_crz_instrumentation():
#     aux(GateInstrumentation(['crz']), 'example-to-be-instrumented-by-crz.qasm', 'example-instrumented-by-crz.qasm')
#
# def test_cu1_instrumentation():
#     aux(GateInstrumentation(['cu1']), 'example-to-be-instrumented-by-cu1.qasm', 'example-instrumented-by-cu1.qasm')
#
# def test_ccx_instrumentation():
#     aux(GateInstrumentation(['ccx']), 'example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.qasm')
#
# def test_rccx_instrumentation():
#     aux(GateInstrumentation(['rccx']), 'example-to-be-instrumented-by-rccx.qasm', 'example-instrumented-by-rccx.qasm')
#
# def test_cswap_instrumentation():
#     aux(GateInstrumentation(['cswap']), 'example-to-be-instrumented-by-cswap.qasm', 'example-instrumented-by-cswap.qasm')
#
# def test_cu_instrumentation():
#     aux(GateInstrumentation(['cu']), 'example-to-be-instrumented-by-cu.qasm', 'example-instrumented-by-cu.qasm')
#
# def test_cu3_instrumentation():
#     aux(GateInstrumentation(['cu3']), 'example-to-be-instrumented-by-cu3.qasm', 'example-instrumented-by-cu3.qasm')
#
# def test_ccz_instrumentation():
#     aux(GateInstrumentation(['ccz']), 'example-to-be-instrumented-by-ccz.qasm', 'example-instrumented-by-ccz.qasm')
#
# def test_cx_ccx_instrumentation():
#     aux(GateInstrumentation(['cx', 'ccx']), 'example-to-be-instrumented-by-cx-ccx.qasm', 'example-instrumented-by-cx-ccx.qasm')
