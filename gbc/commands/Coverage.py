""" Coverage command. """

import argparse
import pathlib
import pandas as pd
import numpy as np
import prettytable as pt

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS, dumps
from qiskit import transpile
from qiskit.circuit import CircuitInstruction
from qiskit.circuit.library import Initialize
from qiskit_aer import AerSimulator

from .Command import *
from ..constants import *
from ..util import *

SEED: int = 0

def normalize_statevector(statevector: list) -> np.ndarray:
    """
    Normalize a given statevector to ensure the total probability sums to 1.

    :param statevector: List representing a non-normalized statevector.
    :return: Normalized statevector as a NumPy array.
    """
    # Convert input to a NumPy array
    psi = np.array(statevector)
    # Calculate the norm of the statevector
    norm = np.linalg.norm(psi)
    # Normalize the statevector
    return(psi / norm)

class Coverage(Command):

    def __init__(self):
        super().__init__('coverage')

    def set_arguments(self, subparsers: argparse._SubParsersAction) -> None:
        self.parser = subparsers.add_parser('coverage', help="Compute the Gate Branch Coverage (GBC) metric of a given a quantum program (written in QASM) and its input state vector, if any")
        self.parser.add_argument('--input-file', '-i', action='store', help="Path to a quantum program (written in QASM)", required=True, type=pathlib.Path)
        self.parser.add_argument('--input-statevector-file', '-p', action='store', help="Path to a file with the input state vector to initialize the quantum circuit (by default, the circuit is either initialized with a default input state vector, i.e., |00 ··· 0⟩, or any state vector defined within the circuit itself)", required=False, type=pathlib.Path)
        self.parser.add_argument('--output-file', '-o', action='store', help="Path to where the coverage value will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-components-file', action='store', help="Path to where the set of instrumented components will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-measurements-file', action='store', help="Path to where the measurements will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-matrix-file', action='store', help="Path to where the coverage matrix will be written", required=True, type=pathlib.Path)
        self.parser.set_defaults(action=self)

    def __compute_program_coverage(self, matrix, cgates_indexes):
        numerator = 0
        denominator = 0
        for cgate in cgates_indexes:
            eg, cg = self.__compute_eg_and_cg_of_cgate(matrix, cgates_indexes[cgate], cgate)
            numerator += eg
            denominator += 1 + cg
        assert denominator > 0

        coverage = numerator / denominator
        assert coverage >= 0.0 and coverage <= 1.0
        return(coverage)

    def __compute_eg_and_cg_of_cgate(self, matrix, indexes, cgate):
        # Find cgate's coverage data
        begin = indexes[0] - 1 # decrement by one as indexes are 1-based and matrix is 0-based
        end = indexes[-1] - 1 # decrement by one as indexes are 1-based and matrix is 0-based
        cgate_coverage_matrix = slice(matrix, begin, end)
        self._log.debug(f"Coverage matrix of {cgate} is {cgate_coverage_matrix}")

        # Collect cgates' coverages
        row_covs = set()
        for row in cgate_coverage_matrix:
            # Assuming control gates perform lazy `and` comparisons, if a control
            # bit is zero at a certain position, the content of the bits that appear
            # after is irrelevent.  Like in classical computing,
            #   if condition_1 == False and condition_2 == True
            # is exactly the same as
            #   if condition_1 == False
            #
            masked_row = mask_after_first_zero(row)
            # Convert the list to a tuple which makes it hashable (requirement to be
            # added to a set) and save it
            row_covs.add(tuple(masked_row))

        # Compute cgate's coverage value
        eg = len(row_covs)
        cg = len(indexes)
        one_plus_cg = 1.0 + cg
        cgate_coverage = eg / one_plus_cg
        assert cgate_coverage >= 0.0 and cgate_coverage <= 1.0
        self._log.debug(f"Coverage of {cgate} is {cgate_coverage}")

        return(eg,cg)

    """
    Computes the Gate Branch Coverage (GBC) metric of a given (1) a quantum program
    (written in QASM) and (2) its input state vector. It then writes to the
    provided output file the computed metric value.
    """
    def __call__(self, args: argparse.Namespace):
        self._log.debug(f"Executing {self}")

        # Parse arguments
        input_file_path: str = args.input_file.as_posix()
        input_statevector_file_path: str = None
        if args.input_statevector_file is not None:
            input_statevector_file_path: str = args.input_statevector_file.as_posix()
        output_file_path: str = args.output_file.as_posix()
        output_components_file_path: str = args.output_components_file.as_posix()
        output_measurements_file_path: str = args.output_measurements_file.as_posix()
        output_matrix_file_path: str = args.output_matrix_file.as_posix()

        # Load the quantum program from the provided input file
        qc = load(filename=input_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
        self._log.debug(f"Loaded circuit:\n{qc.draw()}")

        # Remove measures at the end of the circuit, if any
        qc.remove_final_measurements()

        if input_statevector_file_path is not None:
            # Load input state vector values
            df = pd.read_csv(input_statevector_file_path)
            self._log.debug(f"Loaded input state vector:\n{df}")
            assert len(df.index) == 1
            statevector = normalize_statevector(df.iloc[0].values.flatten().tolist())

            # Prepend an `initialize` instruction
            qc.data = [CircuitInstruction(
                        operation=Initialize(statevector),
                        qubits=qc.qubits,
                        clbits=qc.clbits,
                       )] + qc.data

        # Measure all qubits
        qc.measure_all()
        self._log.debug(f"Circuit that is going to be executed:\n{qc.draw()}")

        # Run circuit on the simulator
        # Initialize simulator
        simulator = AerSimulator(seed_simulator=SEED)

        # Transpile the circuit for the backend (a quantum simulator or an actual device)
        transpiled_circuit = transpile(qc, simulator, seed_transpiler=SEED)

        # Run multiple shots at once
        result = simulator.run(transpiled_circuit, shots=1000, seed_simulator=SEED).result()
        self._log.debug(f"Result: {result}")

        # Get measurement results, i.e., counts
        counts = result.get_counts()
        # Sort counts by qubit id, in case they are not sorted
        counts = dict(sorted(counts.items()))
        self._log.debug(f"Counts: {counts}")

        # Print out to the provide file, the set of components that have been instrumented
        # and for which coverage would be computed
        fd = open(output_components_file_path, 'w')
        number_of_components = 0
        cgates_indexes = {}
        for i, qreg in enumerate(qc.qregs):
            if bool(PATTERN_INSTRUMENT_GATE.match(qreg.name)) == True:
                # Increment counter, useful for later computations
                number_of_components += 1
                # Write component to the provided file
                name, index, gate_index = parse_qreg_name(qreg.name)
                component = component_name(name, index, gate_index)
                self._log.debug(f"{component}")
                fd.write(f"{component}\n")
                # Given that a quantum control gate, e.g., cx, ccx, etc., might have
                # a different number of control qubits (e.g., cx has one, ccx has two),
                # we must keep the location of such control qubits to compute coverage
                cgates_name = "{}{}{}".format(name, GATE_NAME_SEPARATOR, index)
                if cgates_name in cgates_indexes:
                    cgates_indexes[cgates_name].append(i)
                else:
                    cgates_indexes[cgates_name] = [i]
        fd.close()
        assert number_of_components > 0
        self._log.debug(f"{cgates_indexes}")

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
        self._log.debug(f"{impr_counts}")
        fd.write(f"{impr_counts}\n")
        fd.close()

        # Compute coverage matrix
        matrix = []
        for meas in counts:
            # Get quantum registers that hold instrumentation data as a bitstring
            qregs_as_bitstring = meas[:number_of_components]
            # Convert it to a list of chars
            qregs_as_list_chart = list(qregs_as_bitstring)
            # Revert it, as the qregs are measured in opposite order
            qregs_as_list_chart.reverse()
            # Convert the '0' and '1' into integers, i.e., 0 and 1, respectively
            qregs_as_list_int = list(map(int, qregs_as_list_chart))
            # Save it
            matrix.append(qregs_as_list_int)
        self._log.debug(f"Coverage matrix {matrix}")
        # Print out to the provided file, the computed coverage matrix
        p = pt.PrettyTable()
        p.add_rows(matrix)
        fd = open(output_matrix_file_path, 'w')
        matrix_str = p.get_string(header=False, border=False, padding_width=0)
        fd.write(f"{matrix_str}\n")
        fd.close()

        # Compute gate branch coverage
        coverage = self.__compute_program_coverage(matrix, cgates_indexes)
        self._log.debug(f"Overall coverage {coverage}")
        # Print out to the provided file, the computed coverage
        fd = open(output_file_path, 'w')
        fd.write(f"{coverage}\n")
        fd.close()
