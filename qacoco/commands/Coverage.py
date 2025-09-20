""" Coverage command. """

import sys
import argparse
import pathlib
import random
import os
import pandas as pd
import numpy as np

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS, dumps
from qiskit.circuit import CircuitInstruction
from qiskit.circuit.library import Initialize
from qiskit_aer import AerSimulator

from .Command import *
from ..constants import *
from ..util import *

class Coverage(Command):

    def __init__(self):
        super().__init__('coverage')

    def set_arguments(self, subparsers: argparse._SubParsersAction) -> None:
        self.parser = subparsers.add_parser('coverage', help="Compute the coverage of a given a quantum program (written in QASM) and its input state vector, if any")
        self.parser.add_argument('--input-file', '-i', action='store', help="Path to a quantum program (written in QASM)", required=True, type=pathlib.Path)
        self.parser.add_argument('--input-data-file', '-p', action='store', help="Path to a file with the input data (as a quantum circuit in QASM format) to initialize the quantum circuit (by default, the circuit is either initialized with a default input state vector, i.e., |00 ··· 0⟩, or any data defined within the circuit itself)", required=False, type=pathlib.Path)
        self.parser.add_argument('--num-shots', help='Number of shots', required=False, nargs='?', type=int, default=10)
        self.parser.add_argument('--seed', help='Seed used by the simulator', required=False, nargs='?', type=int, default=0)
        self.parser.add_argument('--output-file', '-o', action='store', help="Path to where the coverage value will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-components-file', action='store', help="Path to where the set of instrumented components will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-measurements-file', action='store', help="Path to where the measurements will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-matrix-file', action='store', help="Path to where the coverage matrix will be written", required=True, type=pathlib.Path)
        self.parser.set_defaults(action=self)

    def __compute_program_condition_coverage(self, matrix):
        numerator = 0
        denominator = 0
        for cgate in set(matrix.columns):
            # Get cgate's coverage data
            cgate_coverage_matrix = matrix.loc[:, matrix.columns == cgate]
            self._log.debug("Coverage matrix of %s is\n%s", cgate, cgate_coverage_matrix)
            # Remove duplicates
            cov = cgate_coverage_matrix.drop_duplicates()
            # Compute number of conditions that have satisfied
            num_conditions = cov.nunique().sum()
            # Compute number of cx gates, i.e., number of columns in the dataframe
            num_cx_gates = len(cov.columns)
            # Append data
            numerator += num_conditions
            denominator += 2 * num_cx_gates
            self._log.debug("Condition coverage of %s is %s", cgate, num_conditions / pow(2, num_cx_gates))
        assert denominator > 0

        coverage = numerator / denominator
        assert coverage >= 0.0 and coverage <= 1.0
        return(numerator, denominator, coverage)

    def __compute_program_decision_coverage(self, matrix):
        numerator = 0
        denominator = 0
        for cgate in set(matrix.columns):
            # Get cgate's coverage data
            cgate_coverage_matrix = matrix.loc[:, matrix.columns == cgate]
            self._log.debug("Coverage matrix of %s is\n%s", cgate, cgate_coverage_matrix)
            # Remove duplicates
            cov = cgate_coverage_matrix.drop_duplicates()
            # Compute number of cx gates, i.e., number of columns in the dataframe
            num_cx_gates = len(cov.columns)
            # Is the 111...111 bitstring in the slice?  If so, the true decision/branch
            # has been covered
            a = np.array([1] * num_cx_gates)
            true_branch = 1 if a in cov.values else 0
            # Remove the 111...111 bitstring from the slice, if any, and check whether
            # there is any other interaction with the branch.  If so, the false decision/branch
            # has been covered
            b = np.array([0] * num_cx_gates)
            false_branch = 1 if b in cov.values else 0
            # Append data
            numerator += (true_branch + false_branch)
            denominator += 2
            self._log.debug("Decision coverage of %s is %s", cgate, (true_branch + false_branch) / 2)
        assert denominator > 0

        coverage = numerator / denominator
        assert coverage >= 0.0 and coverage <= 1.0
        return(numerator,denominator,coverage)

    def __compute_program_path_coverage(self, matrix):
        numerator = 0
        denominator = 0
        for cgate in set(matrix.columns):
            # Get cgate's coverage data
            cgate_coverage_matrix = matrix.loc[:, matrix.columns == cgate]
            self._log.debug("Coverage matrix of %s is\n%s", cgate, cgate_coverage_matrix)
            # Remove duplicates
            cov = cgate_coverage_matrix.drop_duplicates()
            # Compute number of conditions that have satisfied
            num_conditions = len(cov.index)
            # Compute number of cx gates, i.e., number of columns in the dataframe
            num_cx_gates = len(cov.columns)
            # Append data
            numerator += num_conditions
            denominator += pow(2, num_cx_gates)
            self._log.debug("Path coverage of %s is %s", cgate, num_conditions / pow(2, num_cx_gates))
        assert denominator > 0

        coverage = numerator / denominator
        assert coverage >= 0.0 and coverage <= 1.0
        return(numerator, denominator, coverage)

    """
    Computes the coverage of a given (1) a quantum program (written in QASM) and
    (2) its input state vector. It then writes to the provided output file the
    computed metric value.
    """
    def __call__(self, args: argparse.Namespace):
        self._log.debug("Executing %s", self.name)

        # Parse arguments
        input_file_path: str = args.input_file.as_posix()
        input_data_file_path: str = None
        if args.input_data_file is not None:
            input_data_file_path: str = args.input_data_file.as_posix()
        num_shots: int = args.num_shots
        seed: int = args.seed
        output_file_path: str = args.output_file.as_posix()
        output_components_file_path: str = args.output_components_file.as_posix()
        output_measurements_file_path: str = args.output_measurements_file.as_posix()
        output_matrix_file_path: str = args.output_matrix_file.as_posix()

        # Set environment-level seed (affects Python's hash functions)
        os.environ['PYTHONHASHSEED'] = str(seed)
        # Set seed for Python's random module
        random.seed(seed)
        # Set seed for NumPy
        np.random.seed(seed)

        # Load the quantum program from the provided input file
        qc = load(filename=input_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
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
        # Convert the results computed by the simulator into a dataframe where
        # each colum represents each creg measured
        #

        # Get cregs
        assert len(result.results) == 1
        cregs = result.results[0].header['creg_sizes']
        assert len(cregs) == len(qc.cregs)
        self._log.debug("Cregs: %s", cregs)
        # Flatten cregs into column names
        cregs = [name for name, count in cregs for _ in range(count)]
        assert sorted(set(cregs)) == sorted([creg.name for creg in qc.cregs])
        # Create empty dataframe with cregs' names
        df = pd.DataFrame(columns=cregs)

        # Get measurement results, i.e., counts
        counts = result.get_counts()
        self._log.debug("Counts: %s", counts)
        # Turn counts into rows
        for key, val in counts.items():
            # Remove any white/blank space
            row = key.replace(' ', '')
            # Distribute counts across the columns
            row = list(row)
            # Revert it, as the qregs are measured in opposite order
            row = row[::-1]
            # Append counts
            df.loc[len(df)] = [int(r) for r in row]

        self._log.debug("Dataframe (original):\n%s", df)
        df.to_csv(output_measurements_file_path, sep=' ', index=False, header=True)

        # Remove any column that does not correspond to the cregs added by the instrumentation
        df = df.filter(regex=PATTERN_CREG_INSTRUMENT)
        self._log.debug("Dataframe (after removing cregs not related to the instrumentation):\n%s", df)

        # Print out to the provide file, the set of components that have been instrumented
        # and for which coverage would be computed
        fd = open(output_components_file_path, 'w')
        for creg_id in list(df.columns):
            assert bool(PATTERN_CREG_INSTRUMENT.match(creg_id)) == True
            # Write component to the provided file
            name, index, cxindex = parse_creg_name(creg_id)
            component = component_name(name, index, cxindex)
            self._log.debug("%s", component)
            fd.write(f"{component}\n")

            # Given that a quantum control gate, e.g., cx, ccx, etc., might have
            # a different number of control qubits (e.g., cx has one, ccx has two),
            # we must keep the location of such control qubits to compute coverage
            creg_short_id = "{}{}{}".format(name, GATE_NAME_SEPARATOR, index)
            self._log.debug("%s", creg_short_id)
            # Rename column in df
            df = df.rename(columns={creg_id: creg_short_id})
        self._log.debug("Dataframe (after renaming columns):\n%s", df)

        # Print out to the provided file, the coverage matrix
        df.to_csv(output_matrix_file_path, sep=' ', index=False, header=False)

        # Compute condition coverage
        condition_coverage = self.__compute_program_condition_coverage(df)
        self._log.debug("Overall condition coverage %s", condition_coverage)

        # Compute decision coverage
        decision_coverage = self.__compute_program_decision_coverage(df)
        self._log.debug("Overall decision coverage %s", decision_coverage)

        # Compute path coverage
        path_coverage = self.__compute_program_path_coverage(df)
        self._log.debug("Overall path coverage %s", path_coverage)

        # Print out to the provided file, the computed coverage
        fd = open(output_file_path, 'w')
        fd.write("num_covered_conditions,num_conditions,condition_coverage,num_covered_decisions,num_decisions,decision_coverage,num_covered_paths,num_paths,path_coverage\n")
        fd.write(f"{condition_coverage[0]},{condition_coverage[1]},{condition_coverage[2]},{decision_coverage[0]},{decision_coverage[1]},{decision_coverage[2]},{path_coverage[0]},{path_coverage[1]},{path_coverage[2]}\n")
        fd.close()
