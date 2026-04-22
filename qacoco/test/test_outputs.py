import os
from pathlib import Path
import pickle
import numpy as np

from qiskit import QuantumCircuit, transpile
from qiskit.qasm2 import load, LEGACY_CUSTOM_INSTRUCTIONS
from qiskit_aer import AerSimulator

from ..commands import Instrument

TEST_SCRIPT_DIR: Path = Path(os.path.dirname(os.path.realpath(__file__)))

SEED=0
SHOTS=1024

GATES_INSTRUMENTABLE = Instrument()._gates_instrumentable

def load_qasm_program(program_path: str):
    # Load program
    qc = load(filename=program_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
    # Transpile quantum control gates as it is done by the `instrument` command
    transpiled_qc = qc.copy_empty_like()
    for i, instruction in enumerate(qc.data):
        if instruction.operation.name not in GATES_INSTRUMENTABLE:
            # If the instruction is not one of the controlled gates, add it to the transpiled circuit
            transpiled_qc.append(instruction)
        else: # Transpile it
            # Create a temporary circuit to perform transpilation of the controlled gate
            tmp_transpiled_qc = qc.copy_empty_like()
            tmp_transpiled_qc.append(instruction)
            # Transpile the controlled gate to QE hardware primitives, i.e., 'u1', 'u2', 'u3', 'cx', 'id'
            # https://github.com/Qiskit/qiskit/blob/main/qiskit/qasm/libs/qelib1.inc#L4-L17
            tmp_transpiled_qc = transpile(tmp_transpiled_qc, basis_gates=['u1', 'u2', 'u3', 'cx', 'id'], seed_transpiler=0, optimization_level=0)
            # Append the transpiled instruction to the transpiled circuit
            transpiled_qc.compose(tmp_transpiled_qc, front=False, inplace=True)
    return(transpiled_qc)

def load_ser_program(program_path: str):
    # Load program
    with open(program_path, 'rb') as f:
        qc = pickle.load(f)
    return(qc)

def run_program(qc: QuantumCircuit, input_data_file_path: str | None = None):
    # Init a simulator
    simulator = AerSimulator(seed_simulator=SEED)

    # Load input data, if any
    if input_data_file_path != None:
        input_data_qc = load(filename=input_data_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
        print(f"Input data as circuit:\n{input_data_qc.draw()}")
        # Prepend the input circuit to the circuit under test
        qc.compose(input_data_qc, front=True, inplace=True)

    # Run program
    job    = simulator.run(qc, shots=SHOTS, seed_simulator=SEED)
    result = job.result()
    counts = result.get_counts()

    return(result, counts)

def template(original_program_path: str, instrumented_program_path: str, input_data_file_path: str | None = None):
    # Load original program
    qc_orig  = load_qasm_program(os.path.join(TEST_SCRIPT_DIR, 'input', original_program_path))
    # Load instrumented program
    qc_instr = load_ser_program(os.path.join(TEST_SCRIPT_DIR, 'output', instrumented_program_path))

    # Run original program
    result_orig, counts_orig = run_program(qc_orig, None if input_data_file_path == None else os.path.join(TEST_SCRIPT_DIR, 'input', input_data_file_path))
    print(f"Result (original): {result_orig}")
    print(f"Counts (original): {counts_orig}")

    # Run instrumented program
    result_instr, counts_instr = run_program(qc_instr, None if input_data_file_path == None else os.path.join(TEST_SCRIPT_DIR, 'input', input_data_file_path))
    print(f"Result (instrumented): {result_instr}")
    print(f"Counts (instrumented): {counts_instr}")

    # Sort counts
    sorted_counts_orig = dict(sorted(counts_orig.items()))
    sorted_counts_instr = dict(sorted(counts_instr.items()))

    # Original's measurements should be equal to Instrumented's measurements
    assert sorted_counts_orig.keys() == sorted_counts_instr.keys()

    # Original's counts should be equal to Instrumented's counts or at least equivalent,
    # in case transpilation might have change the order of gates (see the discussion
    # [here](https://github.com/Qiskit/qiskit/issues/15327))
    for key in sorted_counts_orig.keys():
        p_orig = sorted_counts_orig[key] / SHOTS
        p_intr = sorted_counts_instr[key] / SHOTS
        print(f"{key}: {p_orig} vs {p_intr}")
        assert np.isclose(p_orig, p_intr, atol=1e-02) == True

def test_original_vs_instrumented_output_ccx():
    template('example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.ser')

def test_original_vs_instrumented_output_ccx_ccx():
    template('example-to-be-instrumented-by-ccx-ccx.qasm', 'example-instrumented-by-ccx-ccx.ser')

def test_original_vs_instrumented_output_cx():
    template('example-to-be-instrumented-by-cx.qasm', 'example-instrumented-by-cx.ser')

def test_original_vs_instrumented_output_cp():
    template('example-to-be-instrumented-by-cp.qasm', 'example-instrumented-by-cp.ser')

def test_original_vs_instrumented_output_cy():
    template('example-to-be-instrumented-by-cy.qasm', 'example-instrumented-by-cy.ser')

def test_original_vs_instrumented_output_cz():
    template('example-to-be-instrumented-by-cz.qasm', 'example-instrumented-by-cz.ser')

def test_original_vs_instrumented_output_ch():
    template('example-to-be-instrumented-by-ch.qasm', 'example-instrumented-by-ch.ser')

def test_original_vs_instrumented_output_crx():
    template('example-to-be-instrumented-by-crx.qasm', 'example-instrumented-by-crx.ser')

def test_original_vs_instrumented_output_cry():
    template('example-to-be-instrumented-by-cry.qasm', 'example-instrumented-by-cry.ser')

def test_original_vs_instrumented_output_crz():
    template('example-to-be-instrumented-by-crz.qasm', 'example-instrumented-by-crz.ser')

def test_original_vs_instrumented_output_cu1():
    template('example-to-be-instrumented-by-cu1.qasm', 'example-instrumented-by-cu1.ser')

def test_original_vs_instrumented_output_rccx():
    template('example-to-be-instrumented-by-rccx.qasm', 'example-instrumented-by-rccx.ser')

def test_original_vs_instrumented_output_cswap():
    template('example-to-be-instrumented-by-cswap.qasm', 'example-instrumented-by-cswap.ser')

def test_original_vs_instrumented_output_cswap_paper():
    template('example-to-be-instrumented-by-cswap-paper.qasm', 'example-instrumented-by-cswap-paper.ser')

def test_original_vs_instrumented_output_cu():
    template('example-to-be-instrumented-by-cu.qasm', 'example-instrumented-by-cu.ser')

def test_original_vs_instrumented_output_cu3():
    template('example-to-be-instrumented-by-cu3.qasm', 'example-instrumented-by-cu3.ser')

def test_original_vs_instrumented_output_cx_ccx():
    template('example-to-be-instrumented-by-cx-ccx.qasm', 'example-instrumented-by-cx-ccx.ser')

def test_original_vs_instrumented_output_rcccx():
    template('example-to-be-instrumented-by-rcccx.qasm', 'example-instrumented-by-rcccx.ser')

def test_original_vs_instrumented_output_cs():
    template('example-to-be-instrumented-by-cs.qasm', 'example-instrumented-by-cs.ser')

def test_original_vs_instrumented_output_dcx():
    template('example-to-be-instrumented-by-dcx.qasm', 'example-instrumented-by-dcx.ser')

def test_original_vs_instrumented_output_ccz():
    template('example-to-be-instrumented-by-ccz.qasm', 'example-instrumented-by-ccz.ser')

def test_original_vs_instrumented_output_ecr():
    template('example-to-be-instrumented-by-ecr.qasm', 'example-instrumented-by-ecr.ser')

def test_original_vs_instrumented_output_csdg():
    template('example-to-be-instrumented-by-csdg.qasm', 'example-instrumented-by-csdg.ser')

def test_original_vs_instrumented_output_csx():
    template('example-to-be-instrumented-by-csx.qasm', 'example-instrumented-by-csx.ser')

def test_original_vs_instrumented_output_c3sx():
    template('example-to-be-instrumented-by-c3sx.qasm', 'example-instrumented-by-c3sx.ser')

def test_original_vs_instrumented_output_ghz_indep_qiskit_2():
    template('ghz_indep_qiskit_2.qasm', 'ghz_indep_qiskit_2.ser')

def test_original_vs_instrumented_output_ccx_with_input_data():
    template('example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.ser', 'ucnot_3q_input.qasm')

def test_original_vs_instrumented_output_ccx_ccx_with_input_data():
    template('example-to-be-instrumented-by-ccx-ccx.qasm', 'example-instrumented-by-ccx-ccx.ser', 'ucnot_3q_input.qasm')

def test_original_vs_instrumented_output_cx_with_input_data():
    template('example-to-be-instrumented-by-cx.qasm', 'example-instrumented-by-cx.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_cp_with_input_data():
    template('example-to-be-instrumented-by-cp.qasm', 'example-instrumented-by-cp.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_cy_with_input_data():
    template('example-to-be-instrumented-by-cy.qasm', 'example-instrumented-by-cy.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_cz_with_input_data():
    template('example-to-be-instrumented-by-cz.qasm', 'example-instrumented-by-cz.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_ch_with_input_data():
    template('example-to-be-instrumented-by-ch.qasm', 'example-instrumented-by-ch.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_crx_with_input_data():
    template('example-to-be-instrumented-by-crx.qasm', 'example-instrumented-by-crx.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_cry_with_input_data():
    template('example-to-be-instrumented-by-cry.qasm', 'example-instrumented-by-cry.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_crz_with_input_data():
    template('example-to-be-instrumented-by-crz.qasm', 'example-instrumented-by-crz.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_cu1_with_input_data():
    template('example-to-be-instrumented-by-cu1.qasm', 'example-instrumented-by-cu1.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_rccx_with_input_data():
    template('example-to-be-instrumented-by-rccx.qasm', 'example-instrumented-by-rccx.ser', 'ucnot_3q_input.qasm')

def test_original_vs_instrumented_output_cswap_with_input_data():
    template('example-to-be-instrumented-by-cswap.qasm', 'example-instrumented-by-cswap.ser', 'ucnot_3q_input.qasm')

def test_original_vs_instrumented_output_cswap_paper_with_input_data():
    template('example-to-be-instrumented-by-cswap-paper.qasm', 'example-instrumented-by-cswap-paper.ser', 'ucnot_3q_input.qasm')

def test_original_vs_instrumented_output_cu_with_input_data():
    template('example-to-be-instrumented-by-cu.qasm', 'example-instrumented-by-cu.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_cu3_with_input_data():
    template('example-to-be-instrumented-by-cu3.qasm', 'example-instrumented-by-cu3.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_cx_ccx_with_input_data():
    template('example-to-be-instrumented-by-cx-ccx.qasm', 'example-instrumented-by-cx-ccx.ser', 'ucnot_3q_input.qasm')

def test_original_vs_instrumented_output_rcccx_with_input_data():
    template('example-to-be-instrumented-by-rcccx.qasm', 'example-instrumented-by-rcccx.ser', 'ucnot_4q_input.qasm')

def test_original_vs_instrumented_output_cs_with_input_data():
    template('example-to-be-instrumented-by-cs.qasm', 'example-instrumented-by-cs.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_dcx_with_input_data():
    template('example-to-be-instrumented-by-dcx.qasm', 'example-instrumented-by-dcx.ser', 'ucnot_3q_input.qasm')

def test_original_vs_instrumented_output_ccz_with_input_data():
    template('example-to-be-instrumented-by-ccz.qasm', 'example-instrumented-by-ccz.ser', 'ucnot_3q_input.qasm')

def test_original_vs_instrumented_output_ecr_with_input_data():
    template('example-to-be-instrumented-by-ecr.qasm', 'example-instrumented-by-ecr.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_csdg_with_input_data():
    template('example-to-be-instrumented-by-csdg.qasm', 'example-instrumented-by-csdg.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_csx_with_input_data():
    template('example-to-be-instrumented-by-csx.qasm', 'example-instrumented-by-csx.ser', 'ucnot_2q_input.qasm')

def test_original_vs_instrumented_output_c3sx_with_input_data():
    template('example-to-be-instrumented-by-c3sx.qasm', 'example-instrumented-by-c3sx.ser', 'ucnot_4q_input.qasm')
