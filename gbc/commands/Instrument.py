""" Instrument command. """

import argparse
import pathlib

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS, dumps
from qiskit import QuantumCircuit, QuantumRegister, transpile
from qiskit.circuit import Qubit, CircuitInstruction, Instruction, Clbit, ClassicalRegister
from qiskit.circuit.library import *
from qiskit_aer import AerSimulator

from .Command import *
from ..util import *
from ..constants import *

class GateInstrumentation:

    def __init__(self, _gates_instrumentable: list):
        self._gates_instrumentable = _gates_instrumentable
        self._log = logging.getLogger(__file__)

    """
    :param instruction: QuantumInstruction object to get the range of qubits.
    :return: range. The range of control qubits of the provided instruction.
    """
    def get_range_of_qubits(self, instruction: CircuitInstruction) -> range:
        return range(len(instruction.qubits) - 1)

    """
    :param qc: QuantumCircuit object to apply the instrumentation.
    :return: None. The circuit is modified in place.
    """
    def apply(self, qc: QuantumCircuit, transpile_it: bool) -> None:
        # Do we need to transpile the quantum circuit?
        if transpile_it == True:
            # Create new quantum circuit to hold the sliced instructions
            sliced_qc = QuantumCircuit(qc.qubits, qc.clbits)
            # Create a quantum register
            qreg = QuantumRegister(1, NAME_INJECTED_CREG)
            qubit = Qubit(qreg, 0)
            # Append the new quantum register to the quantum circuit under instrumentation
            qc.add_bits([qubit])
            qc.add_register(qreg)
            # Create temporary array to build the instrumented quantum circuit incrementally
            new_qc_data = []
            for i, instruction in enumerate(qc.data):
                self._log.debug("%s %s %s", str(i), instruction.operation.name, str([qc.find_bit(q).index for q in instruction.qubits]))
                # Reset sliced quantum circuit
                sliced_qc.data = []
                # Add instruction to transpile to the sliced quantum circuit
                sliced_qc.data.append(qc.data[i])
                # Transpile instruction to QE hardware primitives, i.e., 'u1', 'u2', 'u3', 'cx', 'id'
                # https://github.com/Qiskit/qiskit/blob/main/qiskit/qasm/libs/qelib1.inc#L4-L17
                sliced_qc = transpile(sliced_qc, backend=AerSimulator(seed_simulator=0), basis_gates=['u1', 'u2', 'u3', 'cx', 'id'], seed_transpiler=0, optimization_level=3)
                transpiled_cx_index = 1
                # Iterate over the sliced quantum circuit's instructions
                for sliced_instruction in sliced_qc.data:
                    # Append the transpiled instruction to the temporary array
                    new_qc_data.append(sliced_instruction)
                    # Is instruction one of which we aim to instrument?
                    if sliced_instruction.operation.name in self._gates_instrumentable:
                        # Create a classical register
                        creg_name = build_creg_name(instruction.operation.name, i, transpiled_cx_index)
                        creg = ClassicalRegister(1, creg_name)
                        clbit = Clbit(creg, 0)

                        # Append the new classical register to the quantum circuit under instrumentation
                        qc.add_bits([clbit])
                        qc.add_register(creg)

                        # Create a `CXGate` to the control qubit
                        cx_instruction = CircuitInstruction(
                            operation=Instruction(
                                name=CXGate().name,
                                num_qubits=2,
                                num_clbits=0,
                                params=[]
                            ),
                            qubits=[sliced_instruction.qubits[0], qubit],
                            clbits=[],
                        )
                        new_qc_data.append(cx_instruction)

                        # Create a `Measure` instruction to the injected qubit
                        measure_instruction = CircuitInstruction(
                            operation=Instruction(
                                name=Measure().name,
                                num_qubits=1,
                                num_clbits=1,
                                params=[]
                            ),
                            qubits=[qubit],
                            clbits=[clbit],
                        )
                        new_qc_data.append(measure_instruction)

                        # Create a `Reset` instruction to the injected qubit
                        reset_instruction = CircuitInstruction(
                            operation=Instruction(
                                name=Reset().name,
                                num_qubits=1,
                                num_clbits=0,
                                params=[]
                            ),
                            qubits=[qubit],
                            clbits=[],
                        )
                        new_qc_data.append(reset_instruction)

                        transpiled_cx_index += 1

            # Replace quantum circuit's gates with the temporary array which includes original and instrumented gates
            qc.data = new_qc_data

class Instrument(Command):

    def __init__(self):
        self._gates_instrumentable = [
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
            ECRGate().name,
            CXGate().name
        ]
        super().__init__('instrument')

    def set_arguments(self, subparsers: argparse._SubParsersAction) -> None:
        self.parser = subparsers.add_parser('instrument', help='Instrument a given a quantum program (written in QASM)')
        self.parser.add_argument('--input-file', '-i', action='store', help="Path to a quantum program (written in QASM)", required=True, type=pathlib.Path)
        self.parser.add_argument('--output-file', '-o', action='store', help="Path to where the instrumented quantum program will be written", required=True, type=pathlib.Path)
        self.parser.add_argument('--transpile-it', '-t', action='store_true', help="Transpile the provided quantum program to QE hardware primitives and instrument it", required=False)
        self.parser.set_defaults(action=self)

    """
    Instruments the QASM code in the given input file and writes the instrumented
    code to the provided output file.
    """
    def __call__(self, args: argparse.Namespace):
        self._log.debug("Executing %s", self.name)

        # Parse arguments
        input_file_path: str = args.input_file.as_posix()
        output_file_path: str = args.output_file.as_posix()
        transpile_it: bool = args.transpile_it

        # Load the quantum program from the provided input file
        qc = load(filename=input_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
        self._log.debug("Loaded circuit:\n%s", lambda: qc.draw())

        # Instrument it
        GateInstrumentation(self._gates_instrumentable).apply(qc, transpile_it)
        # Print out instrumented circuit
        self._log.debug("Instrumented circuit:\n%s", lambda: qc.draw())

        # Write the instrumented code to the provided output file
        self._log.debug("Writting the instrumented circuit to %s", output_file_path)
        dump(qc, output_file_path)
