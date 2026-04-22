""" Instrument command. """

import pathlib
import os
import random
import numpy as np
import pickle

from qiskit.qasm2 import load, LEGACY_CUSTOM_INSTRUCTIONS
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import *
from qiskit.quantum_info import Pauli

from .Command import *
from ..util import *

class GateInstrumentation:

    def __init__(self, _gates_instrumentable: list):
        self._gates_instrumentable = _gates_instrumentable
        self._log = logging.getLogger(__file__)

        # Get environment-level seed
        seed = int(os.environ['PYTHONHASHSEED']) if 'PYTHONHASHSEED' in os.environ else 0
        # Set seed for Python's random module
        random.seed(seed)
        # Set seed for NumPy
        np.random.seed(seed)

    """
    :param qc: QuantumCircuit object to apply the instrumentation.
    :param optimization_level: Optimization level [0,3] to control the circuit optimization (0 by default)
    :return: A QuantumCircuit representing the instrumented circuit.
    """
    def apply(self, qc: QuantumCircuit, optimization_level: int = 0) -> QuantumCircuit:
        # Create an empty quantum circuit to hold the instrumented circuit
        instrumented_qc = qc.copy_empty_like()

        # Create a Pauli Z operator
        op = Pauli('Z')

        for i, instruction in enumerate(qc.data, start=1):
            self._log.debug("%s %s %s", str(i), instruction.operation.name, str([qc.find_bit(q).index for q in instruction.qubits]))
            if instruction.operation.name not in self._gates_instrumentable:
                # If the instruction is not one of the controlled gates, add it to the instrumented circuit
                instrumented_qc.append(instruction)
                continue

            # Instruction's control qubit *objects*
            # Special case for some gates where num_ctrl_qubits is not properly defined
            try:
                match instruction.operation.name:
                    case 'rccx' | 'dcx':
                        nctrl = 2
                    case 'rcccx':
                        nctrl = 3
                    case 'ecr':
                        nctrl = 1
                    case _:
                        nctrl = instruction.operation.num_ctrl_qubits
            # Custom gates may not have the attribute num_ctrl_qubits
            except AttributeError:
                continue

            # Create a temporary circuit to perform transpilation of the controlled gate
            tmp_transpiled_qc = qc.copy_empty_like()
            tmp_transpiled_qc.append(instruction)

            # Transpile the controlled gate to QE hardware primitives, i.e., 'u1', 'u2', 'u3', 'cx', 'id'
            # https://github.com/Qiskit/qiskit/blob/main/qiskit/qasm/libs/qelib1.inc#L4-L17
            tmp_transpiled_qc = transpile(tmp_transpiled_qc, basis_gates=['u1', 'u2', 'u3', 'cx', 'id'], seed_transpiler=0, optimization_level=optimization_level)

            transpiled_cx_index = 1
            # Iterate over the transpiled circuit
            for tmp_transpiled_instruction in tmp_transpiled_qc.data:
                # Append the transpiled instruction to the instrumented circuit
                instrumented_qc.data.append(tmp_transpiled_instruction)
                # Is instruction one of which we aim to instrument?
                if tmp_transpiled_instruction.operation.name == 'cx':
                    # Get the index of cx's control qubit
                    control_qubit_index = qc.find_bit(tmp_transpiled_instruction.qubits[0]).index

                    # Create a call to [save_expectation_value](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.library.save_expectation_value.html)
                    value_label = build_cx_value_label(instruction.operation.name, i, transpiled_cx_index)
                    instrumented_qc.save_expectation_value(operator=op, qubits=[control_qubit_index], label=value_label)

                    # Create a call to [save_probabilities](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.library.save_probabilities.html)
                    probability_label = build_cx_probability_label(instruction.operation.name, i, transpiled_cx_index)
                    instrumented_qc.save_probabilities(qubits=[control_qubit_index], label=probability_label)

                    # Increment counter
                    transpiled_cx_index += 1

            control_qubits = instruction.qubits[:nctrl]
            for j, control_qubit in enumerate(control_qubits, start=1):
                # Instruction's control qubit index
                control_qubit_index = qc.find_bit(control_qubit).index

                # Create a call to [save_expectation_value](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.library.save_expectation_value.html)
                value_label = build_gate_value_label(instruction.operation.name, i, j)
                instrumented_qc.save_expectation_value(operator=op, qubits=[control_qubit_index], label=value_label)

                # Create a call to [save_probabilities](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.library.save_probabilities.html)
                probability_label = build_gate_probability_label(instruction.operation.name, i, j)
                instrumented_qc.save_probabilities(qubits=[control_qubit_index], label=probability_label)

        # Return the instrumented quantum circuit
        return(instrumented_qc)

class Instrument(Command):

    def __init__(self):
        self._gates_instrumentable = {
            CXGate().name,
            CYGate().name,
            CZGate().name,
            CHGate().name,
            CRZGate(0).name,
            CRXGate(0).name,
            CRYGate(0).name,
            CPhaseGate(0).name,
            CUGate(0, 0, 0, 0).name,
            CU1Gate(0).name,
            CU3Gate(0, 0, 0).name,
            CCXGate().name,
            C3SXGate().name,
            CCZGate().name,
            CSGate().name,
            CSdgGate().name,
            CSXGate().name,
            DCXGate().name,
            RC3XGate().name,
            CSwapGate().name,
            RCCXGate().name,
            ECRGate().name
        }
        super().__init__('instrument')

    def set_arguments(self, subparsers: argparse._SubParsersAction) -> None:
        self.parser = subparsers.add_parser('instrument', help='Instrument a given a quantum program (written in OpenQASM)')
        self.parser.add_argument('--input-file', '-i', action='store', help="Path to a quantum program (written in OpenQASM)", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-file', '-o', action='store', help="Path to where the instrumented quantum program will be serialized", required=True, type=pathlib.Path)
        self.parser.set_defaults(action=self)

    """
    Instruments the OpenQASM code in the given input file and writes the instrumented
    circuit to the provided output file.
    """
    def __call__(self, args: argparse.Namespace):
        self._log.debug("Executing %s", self.name)

        # Parse arguments
        input_file_path: str = args.input_file.as_posix()
        output_file_path: str = args.output_file.as_posix()

        # Load the quantum program from the provided input file
        qc = load(filename=input_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
        self._log.debug("Loaded circuit:\n%s", lambda: qc.draw())

        # Instrument it
        instrumented_qc = GateInstrumentation(self._gates_instrumentable).apply(qc)
        # Print out instrumented circuit
        self._log.debug("Instrumented circuit:\n%s", lambda: instrumented_qc.draw())

        # Write the instrumented circuit to the provided output file
        self._log.debug("Writting the instrumented circuit to %s", output_file_path)
        with open(output_file_path, 'wb') as fd:
          pickle.dump(instrumented_qc, fd)
