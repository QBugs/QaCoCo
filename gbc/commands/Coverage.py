""" Coverage command. """

import argparse
import pathlib
import pandas as pd
import numpy as np

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS
from qiskit import transpile
from qiskit.circuit import CircuitInstruction
from qiskit.circuit.library import Initialize
from qiskit_aer import AerSimulator

from .Command import *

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
        self.parser = subparsers.add_parser('coverage', help="Compute the Gate Branch Coverage (GBC) metric of a given a quantum program (written in QASM) and its initialization values")
        self.parser.add_argument('--input-file', '-i', action='store', help="Path to a quantum program (written in QASM)", required=True, type=pathlib.Path)
        self.parser.add_argument('--initialization-values-file', '-p', action='store', help="Path to a file with the values to initialize the quantum program", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-file', '-o', action='store', help="Path to where the coverage value will be written", required=True, type=pathlib.Path)
        self.parser.set_defaults(action=self)

    """
    Computes the Gate Branch Coverage (GBC) metric of a given (1) a quantum program
    (written in QASM) and (2) its initialization values. It then writes to the
    provided output file the computed metric value.
    """
    def __call__(self, args: argparse.Namespace):
        self._log.debug(f"Executing {self}")

        # Parse arguments
        input_file_path: str = args.input_file.as_posix()
        initialization_values_file: str = args.initialization_values_file.as_posix()
        output_file_path: str = args.output_file.as_posix()

        # Load the quantum program from the provided input file
        qc = load(filename=input_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)

        # Remove measures at the end of the circuit, if any
        qc.remove_final_measurements()
        self._log.debug(f"Loaded circuit:\n{qc.draw()}")

        # Load initialization values
        df = pd.read_csv(initialization_values_file)
        self._log.debug(f"Loaded initialization values:\n{df}")
        assert len(df.index) == 1
        initialization_values = normalize_statevector(df.iloc[0].values.flatten().tolist())

        # Prepend an `initialize` instruction
        qc.data = [CircuitInstruction(
                    operation=Initialize(initialization_values),
                    qubits=qc.qubits,
                    clbits=qc.clbits,
                   )] + qc.data

        # Measure all qubits
        qc.measure_all()
        self._log.debug(f"New circuit:\n{qc.draw()}")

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

        # Compute coverage
        # TODO
