""" Coverage command. """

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
        self.parser = subparsers.add_parser('coverage', help="Compute the Gate Branch Coverage (GBC) metric of a given a quantum program (written in QASM) and its input state vector, if any")
        self.parser.add_argument('--input-file', '-i', action='store', help="Path to a quantum program (written in QASM)", required=True, type=pathlib.Path)
        self.parser.add_argument('--input-data-file', '-p', action='store', help="Path to a file with the input data (as a quantum circuit in QASM format) to initialize the quantum circuit (by default, the circuit is either initialized with a default input state vector, i.e., |00 ··· 0⟩, or any data defined within the circuit itself)", required=False, type=pathlib.Path)
        self.parser.add_argument('--num-shots', help='Number of shots', required=False, nargs='?', type=int, default=10)
        self.parser.add_argument('--seed', help='Seed used by the simulator', required=False, nargs='?', type=int, default=0)
        self.parser.add_argument('--output-file', '-o', action='store', help="Path to where the coverage value will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-components-file', action='store', help="Path to where the set of instrumented components will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-measurements-file', action='store', help="Path to where the measurements will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-matrix-file', action='store', help="Path to where the coverage matrix will be written", required=True, type=pathlib.Path)
        self.parser.set_defaults(action=self)

    def __compute_program_condition_coverage(self, matrix, cgates):
        numerator = 0
        denominator = 0
        for cgate in set(cgates):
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

    def __compute_program_decision_coverage(self, matrix, cgates):
        numerator = 0
        denominator = 0
        for cgate in set(cgates):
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
            true_branch = 1 if (cov == a).all(1).any() else 0
            # Remove the 111...111 bitstring from the slice, if any, and check whether
            # there is any other interaction with the branch.  If so, the false decision/branch
            # has been covered
            false_branch = 1 if len(cov[~(cov == a).all(axis=1)].index) > 0 else 0
            # Append data
            numerator += (true_branch + false_branch)
            denominator += 2
            self._log.debug("Decision coverage of %s is %s", cgate, (true_branch + false_branch) / 2)
        assert denominator > 0

        coverage = numerator / denominator
        assert coverage >= 0.0 and coverage <= 1.0
        return(numerator,denominator,coverage)

    def __compute_program_path_coverage(self, matrix, cgates):
        numerator = 0
        denominator = 0
        for cgate in set(cgates):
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
    Computes the Gate Branch Coverage (GBC) metric of a given (1) a quantum program
    (written in QASM) and (2) its input state vector. It then writes to the
    provided output file the computed metric value.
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

        # Remove measures at the end of the circuit, if any
        qc.remove_final_measurements()

        if input_data_file_path is not None:
            # Load input data
            input_data_qc = load(filename=input_data_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
            # Remove measures at the end of the circuit, if any
            input_data_qc.remove_final_measurements()
            self._log.debug("Input data:\n%s", lambda: input_data_qc.draw())
            # Prepend the input circuit to the circuit under test
            qc.compose(input_data_qc, front=True, inplace=True)

        # Measure all qubits
        qc.measure_all()
        self._log.debug("Circuit that is going to be executed:\n%s", lambda: qc.draw())

        # Run circuit on the simulator
        # Initialize simulator
        simulator = AerSimulator(seed_simulator=seed)

        # Run multiple shots at once
        result = simulator.run(qc, shots=num_shots, seed_simulator=seed).result()
        self._log.debug("Result: %s", result)
        # Get measurement results, i.e., counts
        counts = result.get_counts()
        # Sort counts by qubit id, in case they are not sorted
        counts = dict(sorted(counts.items()))
        # Remove any space in any key
        counts = {key.replace(' ', ''): value for key, value in counts.items()}
        self._log.debug("Counts: %s", counts)

        # Print out to the provide file, the set of components that have been instrumented
        # and for which coverage would be computed
        fd = open(output_components_file_path, 'w')
        cgates = []
        for creg in qc.cregs:
            if bool(PATTERN_CREG_INSTRUMENT.match(creg.name)) == True:
                # Write component to the provided file
                name, index, cxindex = parse_creg_name(creg.name)
                component = component_name(name, index, cxindex)
                self._log.debug("%s", component)
                fd.write(f"{component}\n")
                # Given that a quantum control gate, e.g., cx, ccx, etc., might have
                # a different number of control qubits (e.g., cx has one, ccx has two),
                # we must keep the location of such control qubits to compute coverage
                cgates_name = "{}{}{}".format(name, GATE_NAME_SEPARATOR, index)
                cgates.append(cgates_name)
        fd.close()
        number_of_components = len(cgates)
        assert number_of_components > 0
        self._log.debug("%s", cgates)

        # Print out to the provide file, the measurements of the circuit with a
        # little tweak so that anyone could easily identify the qubits that are
        # part of the instrumentation.  Given a dictionary of measurements, e.g.,
        #   {'000': 505, '111': 495}
        # it is converted to
        #   {'0|00': 505, '1|11': 495}
        # where the first qubit (or in other words, all qubits before `|`) is
        # qubit that is part of the instrumentation procedure.
        impr_counts = dict()
        for meas in counts:
            new_meas = meas[:number_of_components] + '|' + meas[number_of_components:]
            impr_counts[new_meas] = counts[meas]
        fd = open(output_measurements_file_path, 'w')
        self._log.debug("%s", impr_counts)
        fd.write(f"{impr_counts}\n")
        fd.close()
        number_of_rows = len(counts)
        assert number_of_rows > 0

        # Compute coverage matrix, using a mix of NumPy and Pandas for speed
        columns = cgates + ['probability']
        number_of_columns = len(columns)
        matrix = np.zeros((number_of_rows, number_of_columns), dtype=float) # Preallocate a NumPy array
        for i, meas in enumerate(counts):
            # Get quantum registers that hold instrumentation data as a bitstring
            qregs_as_bitstring = meas[:number_of_components]
            # Revert it, as the qregs are measured in opposite order
            qregs_as_bitstring = qregs_as_bitstring[::-1]
            # Convert the '0' and '1' into integers, i.e., 0 and 1, respectively
            qregs_as_list_int = [int(qubit) for qubit in qregs_as_bitstring]
            # Compute probability
            probability = counts[meas] / num_shots
            # Append coverage and probability
            matrix[i] = qregs_as_list_int + [probability]
        # Convert matrix to Pandas' dataframe, so that we have named columns
        matrix = pd.DataFrame(matrix, columns=columns)
        self._log.debug(f"Coverage matrix\n{matrix}")
        # Print out to the provided file, the computed coverage matrix
        matrix.to_csv(output_matrix_file_path, sep=' ', index=False, header=False)

        # Compute condition coverage
        condition_coverage = self.__compute_program_condition_coverage(matrix, cgates)
        self._log.debug("Overall condition coverage %s", condition_coverage)

        # Compute decision coverage
        decision_coverage = self.__compute_program_decision_coverage(matrix, cgates)
        self._log.debug("Overall decision coverage %s", decision_coverage)

        # Compute path coverage
        path_coverage = self.__compute_program_path_coverage(matrix, cgates)
        self._log.debug("Overall path coverage %s", path_coverage)

        # Print out to the provided file, the computed coverage
        fd = open(output_file_path, 'w')
        fd.write("num_covered_conditions,num_conditions,condition_coverage,num_covered_decisions,num_decisions,decision_coverage,num_covered_paths,num_paths,path_coverage\n")
        fd.write(f"{condition_coverage[0]},{condition_coverage[1]},{condition_coverage[2]},{decision_coverage[0]},{decision_coverage[1]},{decision_coverage[2]},{path_coverage[0]},{path_coverage[1]},{path_coverage[2]}\n")
        fd.close()
