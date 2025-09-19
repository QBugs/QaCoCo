import os
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

from qacoco import PATTERN_CREG_INSTRUMENT


def is_file_nonempty(path):
    return path.is_file() and path.stat().st_size > 0

TEST_SCRIPT_DIR: Path      = Path(os.path.dirname(os.path.realpath(__file__)))
CLI_SCRIPT_FILE_PATH: Path = Path(os.path.join(TEST_SCRIPT_DIR, '..', 'cli.py'))
assert is_file_nonempty(CLI_SCRIPT_FILE_PATH) == True

def template(original_program_path: str, transpiled_program_path: str):

    # Get original measurement values
    qc_orig = QuantumCircuit.from_qasm_file(os.path.join(TEST_SCRIPT_DIR, 'input', original_program_path))
    simulator = AerSimulator()
    job = simulator.run(qc_orig, shots=1000)
    result = job.result()
    original_measurerements = result.get_counts()

    # Get transpiled measurement counts
    qc_trans = QuantumCircuit.from_qasm_file(os.path.join(TEST_SCRIPT_DIR, 'output', transpiled_program_path))
    job = simulator.run(qc_trans, shots=1000)
    result = job.result()
    transpiled_measurements = result.get_counts()
    transpiled_measurements = {key.replace(' ', ''): value for key, value in transpiled_measurements.items()}

    # Get size of original cregs that we did not insert
    cregs = [creg for creg in qc_trans.cregs if bool(PATTERN_CREG_INSTRUMENT.match(creg.name)) == False]
    output_qubits = sum([creg.size for creg in cregs])

    # Slice the transpiled measurements to only keep the original cregs
    sliced_transpiled_measurements = dict()
    for meas in transpiled_measurements:
        new_meas = meas[:output_qubits]
        sliced_transpiled_measurements[new_meas] = transpiled_measurements[meas]

    # Assert original vs transpiled measurements
    assert sliced_transpiled_measurements == original_measurerements


def test_original_vs_transpiled_output_ccx():
    template('example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.qasm')

def test_original_vs_transpiled_output_cx():
    template('example-to-be-instrumented-by-cx.qasm', 'example-instrumented-by-cx.qasm')

def test_original_vs_transpiled_output_cp():
    template('example-to-be-instrumented-by-cp.qasm', 'example-instrumented-by-cp.qasm')

def test_original_vs_transpiled_output_cy():
    template('example-to-be-instrumented-by-cy.qasm', 'example-instrumented-by-cy.qasm')

def test_original_vs_transpiled_output_cz():
    template('example-to-be-instrumented-by-cz.qasm', 'example-instrumented-by-cz.qasm')

def test_original_vs_transpiled_output_ch():
    template('example-to-be-instrumented-by-ch.qasm', 'example-instrumented-by-ch.qasm')

def test_original_vs_transpiled_output_crx():
    template('example-to-be-instrumented-by-crx.qasm', 'example-instrumented-by-crx.qasm')

def test_original_vs_transpiled_output_cry():
    template('example-to-be-instrumented-by-cry.qasm', 'example-instrumented-by-cry.qasm')

def test_original_vs_transpiled_output_crz():
    template('example-to-be-instrumented-by-crz.qasm', 'example-instrumented-by-crz.qasm')

def test_original_vs_transpiled_output_cu1():
    template('example-to-be-instrumented-by-cu1.qasm', 'example-instrumented-by-cu1.qasm')

def test_original_vs_transpiled_output_rccx():
    template('example-to-be-instrumented-by-rccx.qasm', 'example-instrumented-by-rccx.qasm')

def test_original_vs_transpiled_output_cswap():
    template('example-to-be-instrumented-by-cswap.qasm', 'example-instrumented-by-cswap.qasm')

def test_original_vs_transpiled_output_cu():
    template('example-to-be-instrumented-by-cu.qasm', 'example-instrumented-by-cu.qasm')

def test_original_vs_transpiled_output_cu3():
    template('example-to-be-instrumented-by-cu3.qasm', 'example-instrumented-by-cu3.qasm')

def test_original_vs_transpiled_output_cx_ccx():
    template('example-to-be-instrumented-by-cx-ccx.qasm', 'example-instrumented-by-cx-ccx.qasm')

def test_original_vs_transpiled_output_rcccx():
    template('example-to-be-instrumented-by-rcccx.qasm', 'example-instrumented-by-rcccx.qasm')

def test_original_vs_transpiled_output_cs():
    template('example-to-be-instrumented-by-cs.qasm', 'example-instrumented-by-cs.qasm')

def test_original_vs_transpiled_output_dcx():
    template('example-to-be-instrumented-by-dcx.qasm', 'example-instrumented-by-dcx.qasm')

def test_original_vs_transpiled_output_ccz():
    template('example-to-be-instrumented-by-ccz.qasm', 'example-instrumented-by-ccz.qasm')

def test_original_vs_transpiled_output_ecr():
    template('example-to-be-instrumented-by-ecr.qasm', 'example-instrumented-by-ecr.qasm')

def test_original_vs_transpiled_output_csdg():
    template('example-to-be-instrumented-by-csdg.qasm', 'example-instrumented-by-csdg.qasm')

def test_original_vs_transpiled_output_csx():
    template('example-to-be-instrumented-by-csx.qasm', 'example-instrumented-by-csx.qasm')

def test_original_vs_transpiled_output_c3sx():
    template('example-to-be-instrumented-by-c3sx.qasm', 'example-instrumented-by-c3sx.qasm')