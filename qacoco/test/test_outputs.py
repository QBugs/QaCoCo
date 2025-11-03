import os
from pathlib import Path
import pickle
import pandas as pd

from qiskit import QuantumCircuit, transpile
from qiskit.qasm2 import load, LEGACY_CUSTOM_INSTRUCTIONS
from qiskit_aer import AerSimulator

from qacoco.constants import PATTERN_CREG_INSTRUMENT

TEST_SCRIPT_DIR: Path = Path(os.path.dirname(os.path.realpath(__file__)))

SEED=0
SHOTS=1024

def load_qasm_program(program_path: str):
    # Load program
    qc = load(filename=program_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
    qc = transpile(qc, basis_gates=['u1', 'u2', 'u3', 'cx', 'id'], seed_transpiler=SEED, optimization_level=3)
    return(qc)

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

def convert_counts_to_dataframe(result, counts):
    # Get cregs
    assert len(result.results) == 1
    try:
        cregs = result.results[0].header.creg_sizes
    except AttributeError:
        cregs = result.results[0].header['creg_sizes']
    print(f"Cregs: {cregs}")
    # Flatten cregs into column names
    cregs = [name for name, count in cregs for _ in range(count)]
    # Create empty dataframe with cregs' names
    df = pd.DataFrame(columns=cregs)

    # Turn counts into rows
    for key in counts:
        # Remove any white/blank space
        row = key.replace(' ', '')
        # Distribute counts across the columns
        row = list(row)
        # Revert it, as the qregs are measured in opposite order
        row = row[::-1]
        # Append counts
        df.loc[len(df)] = row

    # Remove any column that corresponds to the cregs added by the instrumentation
    df = df.drop(df.filter(regex=PATTERN_CREG_INSTRUMENT).columns, axis=1)

    # Remove duplicated columns
    df = df.drop_duplicates()

    #
    # Sort dataframe to assure the same order of rows
    #
    # Clone it
    df_tmp = df.copy()
    # Make columns unique
    df_tmp.columns = [f"col{i}" for i in range(len(df_tmp.columns))]
    # Sort all rows by all columns
    df_sorted = df_tmp.sort_values(by=list(df_tmp.columns))
    # Fix indexes
    df_sorted = df_sorted.reset_index(drop=True)
    # Revert column names to their original name
    df_sorted.columns = df.columns
    # Replace original object
    df = df_sorted

    return(df)

def template(original_program_path: str, instrumented_program_path: str, input_data_file_path: str | None = None):
    # Load original program
    qc_orig  = load_qasm_program(os.path.join(TEST_SCRIPT_DIR, 'input', original_program_path))
    # Load instrumented program
    qc_instr = load_ser_program(os.path.join(TEST_SCRIPT_DIR, 'output', instrumented_program_path))

    # Run original program
    result_orig, counts_orig = run_program(qc_orig, None if input_data_file_path == None else os.path.join(TEST_SCRIPT_DIR, 'input', input_data_file_path))
    print(f"Result (original): {result_orig}")
    print(f"Counts (original): {counts_orig}")
    df_orig = convert_counts_to_dataframe(result_orig, counts_orig)
    print(f"Dataframe (original):\n{df_orig}")

    # Run instrumented program
    result_instr, counts_instr = run_program(qc_instr, None if input_data_file_path == None else os.path.join(TEST_SCRIPT_DIR, 'input', input_data_file_path))
    print(f"Result (instrumented): {result_instr}")
    print(f"Counts (instrumented): {counts_instr}")
    df_instr = convert_counts_to_dataframe(result_instr, counts_instr)
    print(f"Dataframe (instrumented):\n{df_instr}")

    # Data of cregs (not introduced by the instrumentation) should be the same
    # in the original and the instrumented program
    assert pd.DataFrame.equals(df_orig, df_instr)

def test_original_vs_instrumented_output_ccx():
    template('example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.ser')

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

def test_original_vs_instrumented_output_ccx_with_input_data():
    template('example-to-be-instrumented-by-ccx.qasm', 'example-instrumented-by-ccx.ser', 'ucnot_3q_input.qasm')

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
