import ast
import os
import sys
from pathlib import Path
import tempfile
import pytest
import csv

from qacoco.cli import main
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator


def is_file_nonempty(path):
    return path.is_file() and path.stat().st_size > 0

TEST_SCRIPT_DIR: Path      = Path(os.path.dirname(os.path.realpath(__file__)))
CLI_SCRIPT_FILE_PATH: Path = Path(os.path.join(TEST_SCRIPT_DIR, '..', 'cli.py'))
assert is_file_nonempty(CLI_SCRIPT_FILE_PATH) == True

def template(monkeypatch, original: str, transpiled: str):

    # Create temporary files
    tmp_output_file: Path       = Path(tempfile.NamedTemporaryFile().name)
    tmp_components_file: Path   = Path(tempfile.NamedTemporaryFile().name)
    tmp_measurements_file: Path = Path(tempfile.NamedTemporaryFile().name)
    tmp_matrix_file: Path       = Path(tempfile.NamedTemporaryFile().name)

    try:
        # Simulate args
        monkeypatch.setattr(sys, 'argv', [CLI_SCRIPT_FILE_PATH,
                                          'coverage',
                                          '--input-file', os.path.join(TEST_SCRIPT_DIR, 'output', transpiled),
                                          '--output-file', str(tmp_output_file),
                                          '--output-components-file', str(tmp_components_file),
                                          '--output-measurements-file', str(tmp_measurements_file),
                                          '--output-matrix-file', str(tmp_matrix_file)
                                          ])

        # Run coverage command
        main(sys.argv)

        # Assert automatically generated files
        assert is_file_nonempty(tmp_output_file) == True
        assert is_file_nonempty(tmp_components_file) == True
        assert is_file_nonempty(tmp_measurements_file) == True
        assert is_file_nonempty(tmp_matrix_file) == True

        # Get transpiled computed measurement values
        with tmp_measurements_file.open() as f:
            first_line = f.readline().strip()

        transpiled_measurements = ast.literal_eval(first_line)

        # Get original computed measurement values
        qc = QuantumCircuit.from_qasm_file(os.path.join(TEST_SCRIPT_DIR, 'input', original))
        simulator = AerSimulator()
        job = simulator.run(qc, shots=1000)
        result = job.result()
        # Get measurement counts
        original_measurerements = result.get_counts()

        # TODO correct assert here - 
        assert transpiled_measurements == original_measurerements

    finally:
        # Remove temporary files
        for tmp_file in [tmp_output_file, tmp_components_file, tmp_measurements_file, tmp_matrix_file]:
            tmp_file.unlink(missing_ok=True)

def test_original_vs_transpiled_output_ccx(monkeypatch):
    template(monkeypatch, 'example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.qasm')
