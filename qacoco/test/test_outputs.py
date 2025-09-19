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


def test_original_vs_transpiled_output_ccx(monkeypatch):
    template('example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.qasm')
