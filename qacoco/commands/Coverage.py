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
        self.parser.add_argument('--output-expectation-values-file', action='store', help="Path to where the expectation values computed by save_expectation_value will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-probabilities-file', action='store', help="Path to where the probabilities values computed by save_probabilities will be written", required=True, type=pathlib.Path)
        self.parser.set_defaults(action=self)

    def get_prefix(self, column_name):
        parts = column_name.split('_')
        return '_'.join(parts[:2]) if len(parts) >= 2 else column_name

    def normalize_probs(self, prob_dict):
        for k, v in prob_dict.items():
            while sum(v) != 1.0:
                total = sum(v)
                v_normalized = [p / total for p in v]
                diff = 1.0 - sum(v_normalized)
                v_normalized[-1] += diff
                v = v_normalized
            assert sum(v) == 1.0
            prob_dict[k] = v

    def __compute_program_condition_coverage(self, matrix):
        numerator = 0
        denominator = 0
        # Get condition values
        values_cx = matrix[[c for c in matrix.columns if "_value" in c and "cx" in c.split("_")[1:]]]
        # Separate by controlled gate by finding unique prefixes
        prefixes = sorted({self.get_prefix(c) for c in values_cx.columns if '_' in c})

        # Loop over controlled gates
        for prefix in prefixes:
            group_cols = [c for c in values_cx.columns if c.startswith(prefix + '_')]
            subset = values_cx[group_cols]
            self._log.debug("Cx gates values for controlled gate %s are\n%s", prefix, subset)
            # Compute number of cx gates, i.e., number of columns in the subset dataframe
            num_cx_gates = len(subset.columns)
            denominator += num_cx_gates

            # Loop over cx gates values of controlled gate
            for cx_gate in set(subset.columns):
                # Get cx_gate's data
                cx_gate_condition_coverage_value = subset.loc[:, subset.columns == cx_gate].iloc[0, 0]
                self._log.debug("Cx value of %s is %s", cx_gate, cx_gate_condition_coverage_value)
                # Handle floating point tolerance
                is_plus1  = np.isclose(cx_gate_condition_coverage_value,  1.0, rtol=1e-9, atol=1e-9)
                is_minus1 = np.isclose(cx_gate_condition_coverage_value, -1.0, rtol=1e-9, atol=1e-9)
                # Is there a 1 in the control qubit, i.e., in the first qubit?
                true_branch  = int(is_minus1.any())
                # Is there a 0 in the control qubit, i.e., in the first qubit?
                false_branch = int(is_plus1.any())
                # If neither ±1 seen → count both as seen
                if not (true_branch or false_branch):
                    true_branch  = 1
                    false_branch = 1
                # Append data
                numerator += (true_branch + false_branch)
                self._log.debug("Condition coverage of %s is %s", cx_gate, (true_branch + false_branch) / 2)

            self._log.debug("Condition coverage of %s is %s", prefix, numerator / (2 * num_cx_gates))

        denominator *= 2
        assert denominator > 0
        coverage = numerator / denominator
        assert 0.0 <= coverage <= 1.0

        return numerator, denominator, coverage

    def __compute_jain_index_condition_coverage(self, matrix):
        numerator = 0
        denominator = 0
        # Get condition probabilities
        probs_cx = matrix[[c for c in matrix.columns if "_probability" in c and "cx" in c.split("_")[1:]]]
        # Separate by controlled gate by finding unique prefixes
        prefixes = sorted({self.get_prefix(c) for c in probs_cx.columns if '_' in c})

        # Loop over controlled gates
        for prefix in prefixes:
            group_cols = [c for c in probs_cx.columns if c.startswith(prefix + '_')]
            subset = probs_cx[group_cols]
            self._log.debug("Cx gates probabilities for controlled gate %s are\n%s", prefix, subset)

            # Loop over cx gates probabilities of controlled gate
            for cx_gate in set(subset.columns):
                # Get condition gate coverage data
                cx_probability = probs_cx.loc[:, probs_cx.columns == cx_gate]
                self._log.debug("Condition coverage probability of %s is\n%s", cx_gate, cx_probability)
                # Get condition probabilities for cx gate
                condition_prob_0 = cx_probability.iloc[0, 0][0]
                # self._log.debug("Coverage probability of 0 state for %s is %s", cx_gate, condition_prob_0)
                condition_prob_1 = cx_probability.iloc[0, 0][1]
                # self._log.debug("Coverage probability of 1 state for %s is %s", cx_gate, condition_prob_1)
                # Append data
                numerator += condition_prob_0 + condition_prob_1
                denominator += condition_prob_0 ** 2 + condition_prob_1 ** 2

        jain_cc_index = numerator ** 2 / (2 * len(probs_cx.columns) * denominator)
        is_jain_cc_index_one = np.isclose(jain_cc_index, 1.0, rtol=1e-9, atol=1e-9)
        if is_jain_cc_index_one:
            jain_cc_index = 1.0
        assert 0.0 <= jain_cc_index <= 1.0

        return jain_cc_index

    def __compute_program_decision_coverage(self, matrix):
        numerator = 0
        denominator = 0
        # Get decision values
        values_no_cx = matrix[[c for c in matrix.columns if "_value" in c and "cx" not in c.split("_")[1:]]]

        # Loop over controlled gates
        for controlled_gate in set(values_no_cx.columns):
            # Get decision gate coverage data
            controlled_gate_decision_coverage_value = values_no_cx.loc[:, values_no_cx.columns == controlled_gate].iloc[0, 0]
            self._log.debug("Controlled gate %s is\n%s", controlled_gate, controlled_gate_decision_coverage_value)
            # Handle floating point tolerance
            is_plus1  = np.isclose(controlled_gate_decision_coverage_value,  1.0, rtol=1e-9, atol=1e-9)
            is_minus1 = np.isclose(controlled_gate_decision_coverage_value, -1.0, rtol=1e-9, atol=1e-9)
            # Is there a 1 in the control qubit, i.e., in the first qubit?
            true_branch  = int(is_minus1.any())
            # Is there a 0 in the control qubit, i.e., in the first qubit?
            false_branch = int(is_plus1.any())
            # If neither ±1 seen → count both as seen
            if not (true_branch or false_branch):
                true_branch  = 1
                false_branch = 1
            # Append data
            numerator += (true_branch + false_branch)
            denominator += 2
            self._log.debug("Decision coverage of %s is %s", controlled_gate, (true_branch + false_branch) / 2)

        assert denominator > 0
        coverage = numerator / denominator
        assert 0.0 <= coverage <= 1.0

        return numerator, denominator, coverage

    def __compute_jain_index_decision_coverage(self, matrix):
        numerator = 0
        denominator = 0
        # Get decision probabilities
        probs_no_cx = matrix[[c for c in matrix.columns if "_probability" in c and "cx" not in c.split("_")[1:]]]

        # Loop over controlled gates
        for controlled_gate in set(probs_no_cx.columns):
            # Get decision gate coverage data
            controlled_gate_decision_prob_value = probs_no_cx.loc[:, probs_no_cx.columns == controlled_gate]
            self._log.debug("Decision coverage probability of %s is\n%s", controlled_gate, controlled_gate_decision_prob_value)
            # Get decision gate probabilities for both branches
            decision_prob_0 = controlled_gate_decision_prob_value.iloc[0, 0][0]
            decision_prob_1 = controlled_gate_decision_prob_value.iloc[0, 0][1]
            # Append data
            numerator += decision_prob_0 + decision_prob_1
            denominator += decision_prob_0 ** 2 + decision_prob_1 ** 2

        jain_dc_index = numerator ** 2 / (2 * len(probs_no_cx.columns) * denominator)
        is_jain_dc_index_one = np.isclose(jain_dc_index, 1.0, rtol=1e-9, atol=1e-9)
        if is_jain_dc_index_one:
            jain_dc_index = 1.0
        assert 0.0 <= jain_dc_index <= 1.0

        return jain_dc_index

    def __compute_program_path_coverage(self, matrix):
        numerator = 1
        total_numerator = 1
        total_cx_gates = 0
        # Get condition values
        values_cx = matrix[[c for c in matrix.columns if "_value" in c and "cx" in c.split("_")[1:]]]
        # Separate by controlled gate by finding unique prefixes
        prefixes = sorted({self.get_prefix(c) for c in values_cx.columns if '_' in c})

        # Loop over controlled gates
        for prefix in prefixes:
            group_cols = [c for c in values_cx.columns if c.startswith(prefix + '_')]
            subset = values_cx[group_cols]
            self._log.debug("Cx gates values for controlled gate %s are\n%s", prefix, subset)
            # Add number of cx gates, i.e., number of columns in the subset dataframe
            total_cx_gates += len(subset.columns)

            # Loop over cx gates values of controlled gate
            for cx_gate in set(subset.columns):
                # Get cx_gate's data
                cx_gate_path_coverage_value = subset.loc[:, subset.columns == cx_gate].iloc[0, 0]
                self._log.debug("Cx value of %s is %s", cx_gate, cx_gate_path_coverage_value)
                # Handle floating point tolerance
                is_plus1  = np.isclose(cx_gate_path_coverage_value,  1.0, rtol=1e-9, atol=1e-9)
                is_minus1 = np.isclose(cx_gate_path_coverage_value, -1.0, rtol=1e-9, atol=1e-9)
                # Is there a 1 in the control qubit, i.e., in the first qubit?
                true_branch  = int(is_minus1.any())
                # Is there a 0 in the control qubit, i.e., in the first qubit?
                false_branch = int(is_plus1.any())
                # If neither ±1 seen → count both as seen
                if not (true_branch or false_branch):
                    true_branch  = 1
                    false_branch = 1
                # Append data
                numerator *= (true_branch + false_branch)

            self._log.debug("Executed paths for %s is %s", prefix, numerator)
            self._log.debug("Path coverage of %s is %s", prefix, numerator / (2 ** len(subset.columns)))
            total_numerator *= numerator
            # Reset numerator for next controlled gate
            numerator = 1

        denominator = 2 ** total_cx_gates
        assert denominator > 0
        coverage = total_numerator / denominator
        assert 0.0 <= coverage <= 1.0

        return total_numerator, denominator, coverage

    def __compute_jain_index_path_coverage(self, matrix):
        numerator = 1
        denominator = Decimal(1)
        total_cx_gates = 0
        # Get condition probabilities
        probs_cx = matrix[[c for c in matrix.columns if "_probability" in c and "cx" in c.split("_")[1:]]]
        # Separate by controlled gate by finding unique prefixes
        prefixes = sorted({self.get_prefix(c) for c in probs_cx.columns if '_' in c})

        # Loop over controlled gates
        for prefix in prefixes:
            group_cols = [c for c in probs_cx.columns if c.startswith(prefix + '_')]
            subset = probs_cx[group_cols]
            self._log.debug("Cx gates probabilities for controlled gate %s are\n%s", prefix, subset)
            total_cx_gates += len(subset.columns)

            # Loop over cx gates probabilities of controlled gate
            for cx_gate in set(subset.columns):
                # Get condition gate coverage data
                cx_probability = probs_cx.loc[:, probs_cx.columns == cx_gate]
                self._log.debug("Path coverage probability of %s is\n%s", cx_gate, cx_probability)
                # Get condition probabilities for cx gate
                condition_prob_0 = cx_probability.iloc[0, 0][0]
                self._log.debug("Coverage probability of 0 state for %s is %s", cx_gate, condition_prob_0)
                condition_prob_1 = cx_probability.iloc[0, 0][1]
                self._log.debug("Coverage probability of 1 state for %s is %s", cx_gate, condition_prob_1)
                # Append data
                numerator *= (condition_prob_0 + condition_prob_1)
                denominator *= Decimal((condition_prob_0 ** 2 + condition_prob_1 ** 2))

        self._log.debug("Executed paths probability numerator is %s", (numerator ** 2))
        self._log.debug("Executed paths probability denominator is %s", (Decimal(2) ** total_cx_gates * denominator))

        assert numerator == 1
        jain_pc_index = (Decimal(numerator ** 2)) / (Decimal(2) ** total_cx_gates * denominator)
        is_jain_pc_index_one = np.isclose(float(jain_pc_index), 1.0, rtol=1e-9, atol=1e-9)
        if is_jain_pc_index_one:
            jain_pc_index = 1.0
        assert 0.0 <= jain_pc_index <= 1.0

        return jain_pc_index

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
        output_probabilities_file_path: str = args.output_probabilities_file.as_posix()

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

        #
        # Convert the results computed by the simulator into 3 dataframes
        # one for counts, one for the expected values, and one for the probability
        # values and write them to their correspondent output files
        #

        result_data = result.data(0)
        self._log.debug("result.data(0):\n%s", result_data)

        counts = result_data['counts']
        self._log.debug("Counts:\n%s", counts)
        value_dict = {k: v for k, v in result_data.items() if '_value' in k}
        self._log.debug("value_dict:\n%s", value_dict)
        prob_dict = {k: v for k, v in result_data.items() if '_probability' in k}
        self.normalize_probs(prob_dict)
        self._log.debug("prob_dict:\n%s", prob_dict)

        # Check that the sum of probabilities for each entry is 1.0
        # for v in prob_dict.values():
        #     print(v)
        #     assert sum(v) == 1.0

        # Check that there is an equal number of expectation values and probability values
        assert len(value_dict) == len(prob_dict)

        # Create DataFrames and write them to their correspondent files
        df_counts = pd.DataFrame(list(counts.items()), columns=['measurement', 'count'])
        self._log.debug("Dataframe (counts):\n%s", df_counts)
        df_counts.to_csv(output_measurements_file_path, sep=',', index=False, header=True)

        df_values = pd.DataFrame([value_dict])
        self._log.debug("Dataframe (values):\n%s", df_values)
        fd = open(output_expectation_values_file_path, 'w')
        fd.write(f"label,value\n")
        for k in value_dict:
            fd.write(f"{k},{value_dict[k]}\n")
        fd.close()

        df_probs = pd.DataFrame([prob_dict])
        self._log.debug("Dataframe (probabilities):\n%s", df_probs)
        fd = open(output_probabilities_file_path, 'w')
        fd.write(f"label,probability_outcome_a,probability_outcome_b\n")
        for k in prob_dict:
            fd.write(f"{k},{prob_dict[k][0]},{prob_dict[k][1]}\n")
        fd.close()

        #
        # Compute decision coverage
        #

        decision_coverage = self.__compute_program_decision_coverage(df_values)
        self._log.debug("Overall decision coverage %s", decision_coverage)
        print("Overall decision coverage:", decision_coverage)

        jain_dc_index = self.__compute_jain_index_decision_coverage(df_probs)
        self._log.debug("Decision coverage Jain's fairness index %s", jain_dc_index)
        print("Decision coverage Jain's fairness index:", jain_dc_index)

        #
        # Compute condition coverage
        #

        condition_coverage = self.__compute_program_condition_coverage(df_values)
        self._log.debug("Overall condition coverage %s", condition_coverage)
        print("Overall condition coverage:", condition_coverage)

        jain_cc_index = self.__compute_jain_index_condition_coverage(df_probs)
        self._log.debug("Condition coverage Jain's fairness index %s", jain_cc_index)
        print("Condition coverage Jain's fairness index:", jain_cc_index)

        #
        # Compute path coverage
        #

        path_coverage = self.__compute_program_path_coverage(df_values)
        self._log.debug("Overall path coverage %s", path_coverage)
        print("Overall path coverage:", path_coverage)

        jain_pc_index = self.__compute_jain_index_path_coverage(df_probs)
        self._log.debug("Path coverage Jain's fairness index %s", jain_pc_index)
        print("Path coverage Jain's fairness index:", jain_pc_index)

        #
        # Print out to the provided file, the computed coverage
        #

        fd = open(output_file_path, 'w')
        fd.write("num_covered_conditions,num_conditions,condition_coverage,jain_cc_index,"
                 "num_covered_decisions,num_decisions,decision_coverage,jain_dc_index,"
                 "num_covered_paths,num_paths,path_coverage,jain_pc_index\n")
        fd.write(f"{condition_coverage[0]},{condition_coverage[1]},{condition_coverage[2]},{jain_cc_index},"
                 f"{decision_coverage[0]},{decision_coverage[1]},{decision_coverage[2]},{jain_dc_index},"
                 f"{path_coverage[0]},{path_coverage[1]},{path_coverage[2]},{jain_pc_index}\n")
        fd.close()
