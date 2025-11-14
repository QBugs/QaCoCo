import os
import sys
from pathlib import Path
import tempfile
import pytest
import csv

from qacoco.cli import main

def is_file_nonempty(path):
    return path.is_file() and path.stat().st_size > 0

TEST_SCRIPT_DIR: Path      = Path(os.path.dirname(os.path.realpath(__file__)))
CLI_SCRIPT_FILE_PATH: Path = Path(os.path.join(TEST_SCRIPT_DIR, '..', 'cli.py'))
assert is_file_nonempty(CLI_SCRIPT_FILE_PATH) == True

def template(monkeypatch, input: str,
   expected_num_covered_conditions: int, expected_num_conditions: int, expected_jain_cc_index: float,
   expected_num_covered_decisions: int, expected_num_decisions: int, expected_jain_dc_index: float,
   expected_num_covered_paths: int, expected_num_paths: int, expected_jain_pc_index: float):

    # Create temporary files
    tmp_output_file: Path = Path(tempfile.NamedTemporaryFile().name)
    tmp_measurements_file: Path = Path(tempfile.NamedTemporaryFile().name)
    tmp_expectation_values_file: Path = Path(tempfile.NamedTemporaryFile().name)
    tmp_probabilities_file: Path = Path(tempfile.NamedTemporaryFile().name)

    try:
        # Simulate args
        monkeypatch.setattr(sys, 'argv', [CLI_SCRIPT_FILE_PATH,
            'coverage',
            '--input-file', os.path.join(TEST_SCRIPT_DIR, 'output', input),
            '--output-file', str(tmp_output_file),
            '--output-measurements-file', str(tmp_measurements_file),
            '--output-expectation-values-file', str(tmp_expectation_values_file),
            '--output-probabilities-file', str(tmp_probabilities_file)
        ])

        # Run coverage
        main(sys.argv)

        # Assert automatically generated files
        assert is_file_nonempty(tmp_output_file) == True
        assert is_file_nonempty(tmp_measurements_file) == True
        assert is_file_nonempty(tmp_expectation_values_file) == True
        assert is_file_nonempty(tmp_probabilities_file) == True

        # Assert computed coverage values
        with tmp_output_file.open() as f:
            reader = csv.reader(f)
            next(reader)  # Skip header
            num_covered_conditions, num_conditions, condition_coverage, jain_cc_index, num_covered_decisions, num_decisions, decision_coverage, jain_dc_index, num_covered_paths, num_paths, path_coverage, jain_pc_index = next(reader)
            assert int(num_covered_conditions) == expected_num_covered_conditions
            assert int(num_conditions)         == expected_num_conditions
            assert float(condition_coverage)   == int(num_covered_conditions) / int(num_conditions)
            assert float(jain_cc_index)        == pytest.approx(expected_jain_cc_index, rel=0.1)
            assert int(num_covered_decisions)  == expected_num_covered_decisions
            assert int(num_decisions)          == expected_num_decisions
            assert float(decision_coverage)    == int(num_covered_decisions) / int(num_decisions)
            assert float(jain_dc_index)        == pytest.approx(expected_jain_dc_index, rel=0.1)
            assert int(num_covered_paths)      == expected_num_covered_paths
            assert int(num_paths)              == expected_num_paths
            assert float(path_coverage)        == int(num_covered_paths) / int(num_paths)
            assert float(jain_pc_index)        == pytest.approx(expected_jain_pc_index, rel=0.1)
    finally:
        # Remove temporary files
        for tmp_file in [tmp_output_file, tmp_measurements_file, tmp_expectation_values_file, tmp_probabilities_file]:
            tmp_file.unlink(missing_ok=True)

def test_cx_coverage(monkeypatch):
    template(monkeypatch, 'example-instrumented-by-cx.ser', 1, 2, 0.5, 1, 2, 0.5, 1, 2, 0.5)

def test_ccx_coverage(monkeypatch):
    template(monkeypatch, 'example-instrumented-by-ccx.ser', 6, 12, 0.5, 2, 4, 0.5, 1, 64, 0.0156)

def test_cswap_paper_coverage(monkeypatch):
    template(monkeypatch, 'example-instrumented-by-cswap-paper.ser', 12, 14, 0.77, 2, 2, 1, 32, 128, 0.25)

def test_ccx_ccx_coverage(monkeypatch):
    template(monkeypatch, 'example-instrumented-by-ccx-ccx.ser', 12, 24, 0.5, 4, 8, 0.5, 1, 4096, 0.000244)

def test_ae_indep_qiskit_11_coverage(monkeypatch):
    template(monkeypatch, 'ae_indep_qiskit_11.ser', 220, 220, 1, 130, 130, 1, 1298074214633706907132624082305024, 1298074214633706907132624082305024, 0.9999999999999951)

def test_qftentangled_indep_qiskit_8_coverage(monkeypatch):
    template(monkeypatch, 'qftentangled_indep_qiskit_8.ser', 126, 126, 1, 70, 70, 1, 9223372036854775808, 9223372036854775808, 0.9999999999999967)
