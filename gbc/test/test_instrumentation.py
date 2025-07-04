import os
import pathlib
import filecmp
import tempfile
import pytest

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS

from ..commands import GateInstrumentation

TEST_SCRIPT_DIR: str = pathlib.Path(__file__).parent.resolve()

def aux(gate: GateInstrumentation, input: str, expected_output: str) -> None:
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', input), custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        gate.apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path, # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', expected_output) # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)

def test_cx_instrumentation():
    aux(GateInstrumentation(['cx']), 'example-to-be-instrumented-by-cx.qasm', 'example-instrumented-by-cx.qasm')

def test_cp_instrumentation():
    aux(GateInstrumentation(['cp']), 'example-to-be-instrumented-by-cp.qasm', 'example-instrumented-by-cp.qasm')

def test_cy_instrumentation():
    aux(GateInstrumentation(['cy']), 'example-to-be-instrumented-by-cy.qasm', 'example-instrumented-by-cy.qasm')

def test_cz_instrumentation():
    aux(GateInstrumentation(['cz']), 'example-to-be-instrumented-by-cz.qasm', 'example-instrumented-by-cz.qasm')

def test_ch_instrumentation():
    aux(GateInstrumentation(['ch']), 'example-to-be-instrumented-by-ch.qasm', 'example-instrumented-by-ch.qasm')

def test_crx_instrumentation():
    aux(GateInstrumentation(['crx']), 'example-to-be-instrumented-by-crx.qasm', 'example-instrumented-by-crx.qasm')

def test_cry_instrumentation():
    aux(GateInstrumentation(['cry']), 'example-to-be-instrumented-by-cry.qasm', 'example-instrumented-by-cry.qasm')

def test_crz_instrumentation():
    aux(GateInstrumentation(['crz']), 'example-to-be-instrumented-by-crz.qasm', 'example-instrumented-by-crz.qasm')

def test_cu1_instrumentation():
    aux(GateInstrumentation(['cu1']), 'example-to-be-instrumented-by-cu1.qasm', 'example-instrumented-by-cu1.qasm')

def test_ccx_instrumentation():
    aux(GateInstrumentation(['ccx']), 'example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.qasm')

def test_rccx_instrumentation():
    aux(GateInstrumentation(['rccx']), 'example-to-be-instrumented-by-rccx.qasm', 'example-instrumented-by-rccx.qasm')

def test_cswap_instrumentation():
    aux(GateInstrumentation(['cswap']), 'example-to-be-instrumented-by-cswap.qasm', 'example-instrumented-by-cswap.qasm')

def test_cu_instrumentation():
    aux(GateInstrumentation(['cu']), 'example-to-be-instrumented-by-cu.qasm', 'example-instrumented-by-cu.qasm')

def test_cu3_instrumentation():
    aux(GateInstrumentation(['cu3']), 'example-to-be-instrumented-by-cu3.qasm', 'example-instrumented-by-cu3.qasm')

def test_cx_ccx_instrumentation():
    aux(GateInstrumentation(['cx', 'ccx']), 'example-to-be-instrumented-by-cx-ccx.qasm', 'example-instrumented-by-cx-ccx.qasm')
