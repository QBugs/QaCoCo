import os
import pathlib
import pickle
import tempfile

from qiskit.qasm2 import load, LEGACY_CUSTOM_INSTRUCTIONS

from ..commands import Instrument
from ..commands import GateInstrumentation

TEST_SCRIPT_DIR: str = pathlib.Path(__file__).parent.resolve()

gates_instrumentable = Instrument()._gates_instrumentable

def aux(gate: GateInstrumentation, input: str, expected_output: str) -> None:
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load program under test
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', input),
                  custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        qc = gate.apply(qc)

        # Write to tmp file the instrumented circuit
        with open(tmp_file_path, 'wb') as fd:
            pickle.dump(qc, fd)

        # Assert the instrumented circuit
        with open(tmp_file_path, 'rb') as instrumented_qc, open(os.path.join(TEST_SCRIPT_DIR, 'output', expected_output), 'rb') as expected_qc:
            assert pickle.load(instrumented_qc) == pickle.load(expected_qc)

    finally:
        # Remove temporary file
        os.remove(tmp_file_path)

def test_cswap_paper_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cswap-paper.qasm', 'example-instrumented-by-cswap-paper.ser')

def test_cx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cx.qasm', 'example-instrumented-by-cx.ser')

def test_cp_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cp.qasm', 'example-instrumented-by-cp.ser')

def test_cy_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cy.qasm', 'example-instrumented-by-cy.ser')

def test_cz_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cz.qasm', 'example-instrumented-by-cz.ser')

def test_ch_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-ch.qasm', 'example-instrumented-by-ch.ser')

def test_crx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-crx.qasm', 'example-instrumented-by-crx.ser')

def test_cry_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cry.qasm', 'example-instrumented-by-cry.ser')

def test_crz_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-crz.qasm', 'example-instrumented-by-crz.ser')

def test_cu1_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cu1.qasm', 'example-instrumented-by-cu1.ser')

def test_ccx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.ser')

def test_ccx_ccx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-ccx-ccx.qasm', 'example-instrumented-by-ccx-ccx.ser')

def test_rccx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-rccx.qasm', 'example-instrumented-by-rccx.ser')

def test_cswap_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cswap.qasm', 'example-instrumented-by-cswap.ser')

def test_cu_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cu.qasm', 'example-instrumented-by-cu.ser')

def test_cu3_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cu3.qasm', 'example-instrumented-by-cu3.ser')

def test_cx_ccx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cx-ccx.qasm', 'example-instrumented-by-cx-ccx.ser')

def test_rcccx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-rcccx.qasm', 'example-instrumented-by-rcccx.ser')

def test_cs_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-cs.qasm', 'example-instrumented-by-cs.ser')

def test_dcx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-dcx.qasm', 'example-instrumented-by-dcx.ser')

def test_ccz_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-ccz.qasm', 'example-instrumented-by-ccz.ser')

def test_ecr_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-ecr.qasm', 'example-instrumented-by-ecr.ser')

def test_csdg_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-csdg.qasm', 'example-instrumented-by-csdg.ser')

def test_csx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-csx.qasm', 'example-instrumented-by-csx.ser')

def test_c3sx_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'example-to-be-instrumented-by-c3sx.qasm', 'example-instrumented-by-c3sx.ser')

def test_ghz_indep_qiskit_2_instrumentation():
    aux(GateInstrumentation(gates_instrumentable), 'ghz_indep_qiskit_2.qasm', 'ghz_indep_qiskit_2.ser')
