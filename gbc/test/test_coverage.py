import os
import sys
from pathlib import Path
import tempfile
import pytest
import csv

from gbc.cli import main

def is_file_nonempty(path):
    return path.is_file() and path.stat().st_size > 0

TEST_SCRIPT_DIR: Path      = Path(os.path.dirname(os.path.realpath(__file__)))
CLI_SCRIPT_FILE_PATH: Path = Path(os.path.join(TEST_SCRIPT_DIR, '..', 'cli.py'))
assert is_file_nonempty(CLI_SCRIPT_FILE_PATH) == True

def test_50_condition_coverage_50_decision_coverage(monkeypatch):
    # Create temporary files
    tmp_output_file       = tempfile.NamedTemporaryFile().name
    tmp_components_file   = tempfile.NamedTemporaryFile().name
    tmp_measurements_file = tempfile.NamedTemporaryFile().name
    tmp_matrix_file       = tempfile.NamedTemporaryFile().name

    try:
        # Simulate args
        monkeypatch.setattr(sys, 'argv', [CLI_SCRIPT_FILE_PATH,
            'coverage',
            '--input-file', os.path.join(TEST_SCRIPT_DIR, 'output', 'example-instrumented-by-cx.qasm'),
            '--output-file', tmp_output_file,
            '--output-components-file', tmp_components_file,
            '--output-measurements-file', tmp_measurements_file,
            '--output-matrix-file', tmp_matrix_file
        ])

        # Run coverage
        main(sys.argv)

        # Assert automatically generated files
        assert is_file_nonempty(tmp_output_file) == True
        assert is_file_nonempty(tmp_components_file) == True
        assert is_file_nonempty(tmp_measurements_file) == True
        assert is_file_nonempty(tmp_matrix_file) == True

        # Assert computed coverage values
        with tmp_output_file.open() as f:
            reader = csv.reader(f)
            next(reader) # Skip header
            num_covered_conditions, num_conditions, condition_coverage, num_covered_decisions, num_decisions, decision_coverage = reader
            assert num_covered_conditions == 1
            assert num_conditions == 1
            assert condition_coverage == 0.5
            assert num_covered_decisions == 1
            assert num_decisions == 1
            assert decision_coverage == 0.5

    finally:
        # Remove temporary files
        for tmp_file in [tmp_output_file, tmp_components_file, tmp_measurements_file, tmp_matrix_file]:
            Path(tmp_file).unlink(missing_ok=True)

def test_50_condition_coverage_100_decision_coverage():
    # TODO
    assert True == False

def test_100_condition_coverage_100_decision_coverage():
    # TODO
    assert True == False
