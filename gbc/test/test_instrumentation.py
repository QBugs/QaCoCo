import os
import pathlib
import filecmp
import tempfile
import pytest

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS

from ..commands import Instrument, CX, CP, CY, CZ, CH, CRX, CRY, CRZ

TEST_SCRIPT_DIR: str = pathlib.Path(__file__).parent.resolve()

def test_cx_instrumentation():
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', 'example-to-be-instrumented-by-cx.qasm'), custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        CX().apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path, # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', 'example-instrumented-by-cx.qasm') # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)


def test_cp_instrumentation():
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', 'example-to-be-instrumented-by-cp.qasm'), custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        CP().apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path, # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', 'example-instrumented-by-cp.qasm') # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)

def test_cy_instrumentation():
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', 'example-to-be-instrumented-by-cy.qasm'), custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        CY().apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path, # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', 'example-instrumented-by-cy.qasm') # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)

def test_cz_instrumentation():
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', 'example-to-be-instrumented-by-cz.qasm'), custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        CZ().apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path, # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', 'example-instrumented-by-cz.qasm') # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)

def test_ch_instrumentation():
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', 'example-to-be-instrumented-by-ch.qasm'), custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        CH().apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path, # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', 'example-instrumented-by-ch.qasm') # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)

def test_crx_instrumentation():
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', 'example-to-be-instrumented-by-crx.qasm'), custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        CRX().apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path, # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', 'example-instrumented-by-crx.qasm') # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)

def test_cry_instrumentation():
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', 'example-to-be-instrumented-by-cry.qasm'), custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        CRY().apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path, # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', 'example-instrumented-by-cry.qasm') # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)

def test_crz_instrumentation():
    # Create temporary file
    tmp_file_path = tempfile.NamedTemporaryFile().name

    try:
        # Load program example
        qc = load(filename=os.path.join(TEST_SCRIPT_DIR, 'input', 'example-to-be-instrumented-by-crz.qasm'), custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Instrument it
        CRZ().apply(qc)

        # Dump instrumented circuit
        dump(qc, tmp_file_path)

        # Assert the instrumented circuit
        assert filecmp.cmp(
            tmp_file_path, # Current output
            os.path.join(TEST_SCRIPT_DIR, 'output', 'example-instrumented-by-crz.qasm') # Expected ouput
        ) == True
    finally:
        # Remove temporary file
        os.remove(tmp_file_path)