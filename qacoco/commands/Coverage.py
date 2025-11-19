""" Coverage command. """

import pickle
import sys
import argparse
import pathlib
import random
import os
import pandas as pd
import numpy as np
from decimal import Decimal
import qiskit.qasm2

from qiskit.qasm2 import load, LEGACY_CUSTOM_INSTRUCTIONS
from qiskit_aer import AerSimulator

from .Command import *
from ..constants import *
from ..util import *
from ..model import *
from ..coverage import *

sys.set_int_max_str_digits(0)

class Coverage(Command):

    def __init__(self):
        super().__init__('coverage')

    def set_arguments(self, subparsers: argparse._SubParsersAction) -> None:
        self.parser = subparsers.add_parser('coverage', help="Compute the coverage of a given an instrumented quantum program and its input state vector, if any")
        self.parser.add_argument('--input-file', '-i', action='store', help="Path to the instrumented quantum program", required=True, type=pathlib.Path)
        self.parser.add_argument('--input-data-file', '-p', action='store', help="Path to a file with the input data (as a quantum circuit in QASM format) to initialize the quantum circuit (by default, the circuit is either initialized with a default input state vector, i.e., |00 ··· 0⟩, or any data defined within the circuit itself)", required=False, type=pathlib.Path)
        self.parser.add_argument('--num-shots', help='Number of shots', required=False, nargs='?', type=int, default=10)
        self.parser.add_argument('--seed', help='Seed used by the simulator', required=False, nargs='?', type=int, default=0)
        self.parser.add_argument('--output-file', '-o', action='store', help="Path to where the coverage value will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-measurements-file', action='store', help="Path to where the measurements and counts will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-expectation-values-file', action='store', help="Path to where the expectation values computed by save_expectation_value and save_probabilities will be written", required=True, type=pathlib.Path)
        self.parser.set_defaults(action=self)

    """
    Computes the coverage of a given (1) an instrumented quantum program and
    (2) its input state vector. It then writes to the provided output file the
    computed metric value.
    """
    def __call__(self, args: argparse.Namespace):
        self._log.debug("Executing %s", self.name)

        #
        # Arguments
        #

        # Parse arguments
        input_file_path: str = args.input_file.as_posix()
        input_data_file_path: str = None
        if args.input_data_file is not None:
            input_data_file_path: str = args.input_data_file.as_posix()
        num_shots: int = args.num_shots
        seed: int = args.seed
        output_file_path: str = args.output_file.as_posix()
        output_measurements_file_path: str = args.output_measurements_file.as_posix()
        output_expectation_values_file_path: str = args.output_expectation_values_file.as_posix()

        #
        # Environment
        #

        # Set seed for Python's random module
        random.seed(seed)
        # Set seed for NumPy
        np.random.seed(seed)

        #
        # Load and run program
        #

        # Load the quantum program from the provided input file
        with open(input_file_path, 'rb') as f:
            qc = pickle.load(f)
        self._log.debug("Loaded circuit:\n%s", lambda: qc.draw())

        if input_data_file_path is not None:
            # Load input data
            input_data_qc = load(filename=input_data_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
            # Remove measures at the end of the circuit, if any
            input_data_qc.remove_final_measurements()
            self._log.debug("Input data:\n%s", lambda: input_data_qc.draw())
            # Prepend the input circuit to the circuit under test
            qc.compose(input_data_qc, front=True, inplace=True)

        # Run circuit on the simulator
        simulator = AerSimulator(seed_simulator=seed)

        # Run multiple shots at once
        result = simulator.run(qc, shots=num_shots, seed_simulator=seed).result()
        self._log.debug("Result: %s", result)

        result_data = result.data(0)
        # ('counts', {'0x0': 10})
        # ('cswap_2_cx_7_value', 0.9999999999999998)
        # ('cswap_2_cx_6_value', 2.7755575615628914e-17)
        # ('cswap_2_cx_5_value', 2.7755575615628914e-17)
        # ('cswap_2_cx_4_value', 2.7755575615628914e-17)
        # ('cswap_2_cx_3_value', 0.9999999999999998)
        # ('cswap_2_cx_2_value', -6.763438352148367e-33)
        # ('cswap_2_cx_1_value', 2.220446049250313e-16)
        # ('cswap_2_value_1', -4.930380657631324e-32)
        # ('cswap_2_probability_1', array([0.5, 0.5]))
        # ('cswap_2_cx_7_probability', array([1.00000000e+00, 2.11415878e-31]))
        # ('cswap_2_cx_5_probability', array([0.5, 0.5]))
        # ('cswap_2_cx_6_probability', array([0.5, 0.5]))
        # ('cswap_2_cx_1_probability', array([0.5, 0.5]))
        # ('cswap_2_cx_4_probability', array([0.5, 0.5]))
        # ('cswap_2_cx_3_probability', array([1.00000000e+00, 1.60753511e-32]))
        # ('cswap_2_cx_2_probability', array([0.5, 0.5]))
        # ...
        self._log.debug("result.data(0):\n%s", result_data)

        # Create a dataframe of counts and write them to their correspondent files
        counts = result_data['counts']
        self._log.debug("Counts:\n%s", counts)
        df_counts = pd.DataFrame(list(counts.items()), columns=['measurement', 'count'])
        self._log.debug("Dataframe (counts):\n%s", df_counts)
        df_counts.to_csv(output_measurements_file_path, sep=',', index=False, header=True)

        # Parse expectation values and probability values in a single data structure
        qp: QuantumProgram = QuantumProgram()
        qp.build(result_data.items())
        self._log.debug(qp)
        fd = open(output_expectation_values_file_path, 'w', encoding="utf-8")
        fd.write(f"{str(qp)}\n")
        fd.close()

        #
        # Compute decision coverage and its jain index
        #

        decision: Decision = Decision()
        decision_coverage = decision.coverage(qp)
        self._log.debug("Overall decision coverage %s", decision_coverage)
        jain_index_decision_coverage = decision.jain_index(qp)
        self._log.debug("Overall decision coverage Jain's fairness index %s", jain_index_decision_coverage)

        #
        # Compute condition coverage and its jain index
        #

        condition: Condition = Condition()
        condition_coverage = condition.coverage(qp)
        self._log.debug("Overall condition coverage %s", condition_coverage)
        jain_index_condition_coverage = condition.jain_index(qp)
        self._log.debug("Overall condition coverage Jain's fairness index %s", jain_index_condition_coverage)

        #
        # Compute path coverage and its jain index
        #

        path: Path = Path()
        path_coverage = path.coverage(qp)
        self._log.debug("Overall path coverage %s", path_coverage)
        jain_index_path_coverage = path.jain_index(qp)
        self._log.debug("Overall path coverage Jain's fairness index %s", jain_index_path_coverage)

        #
        # Print out to the provided file, the computed coverage values and jain indexes
        #

        fd = open(output_file_path, 'w')
        fd.write("num_covered_conditions,num_conditions,condition_coverage,jain_index_condition_coverage,"
                 "num_covered_decisions,num_decisions,decision_coverage,jain_index_decision_coverage,"
                 "num_covered_paths,num_paths,path_coverage,jain_index_path_coverage\n")
        fd.write(f"{condition_coverage[0]},{condition_coverage[1]},{condition_coverage[2]},{jain_index_condition_coverage},"
                 f"{decision_coverage[0]},{decision_coverage[1]},{decision_coverage[2]},{jain_index_decision_coverage},"
                 f"{path_coverage[0]},{path_coverage[1]},{path_coverage[2]},{jain_index_path_coverage}\n")
        fd.close()
