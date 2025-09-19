""" Instrument command. """

import argparse
import pathlib
import os
import random
import numpy as np

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS
from qiskit import QuantumCircuit, QuantumRegister, transpile
from qiskit.circuit import Qubit, CircuitInstruction, Instruction, Clbit, ClassicalRegister
from qiskit.circuit.library import *

from .Command import *
from ..util import *
from ..constants import *

class GateInstrumentation:

    def __init__(self, _gates_instrumentable: list):
        self._gates_instrumentable = _gates_instrumentable
        self._log = logging.getLogger(__file__)

        # Set environment-level seed (affects Python's hash functions)
        os.environ['PYTHONHASHSEED'] = str(0)
        # Set seed for Python's random module
        random.seed(0)
        # Set seed for NumPy
        np.random.seed(0)

    """
    :param qc: QuantumCircuit object to apply the instrumentation.
    :return: None. The circuit is modified in place.
    """
    def apply(self, qc: QuantumCircuit) -> None:
        # Create new quantum circuit to hold the sliced instructions
        tmp_transpiled_qc = QuantumCircuit(qc.qubits, qc.clbits)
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
            if instruction.operation.name not in self._gates_instrumentable:
                # If the instruction is not one of the instrumentable gates, add it to the sliced quantum circuit
                new_qc_data.append(instruction)
                continue
            # Reset sliced quantum circuit
            tmp_transpiled_qc.data = []
            # Add instruction to transpile to the sliced quantum circuit
            tmp_transpiled_qc.data.append(instruction)
            # Transpile instruction to QE hardware primitives, i.e., 'u1', 'u2', 'u3', 'cx', 'id'
            # https://github.com/Qiskit/qiskit/blob/main/qiskit/qasm/libs/qelib1.inc#L4-L17
            tmp_transpiled_qc = transpile(tmp_transpiled_qc, basis_gates=['u1', 'u2', 'u3', 'cx', 'id'], seed_transpiler=0, optimization_level=3)
            transpiled_cx_index = 1
            # Iterate over the sliced quantum circuit's instructions
            for tmp_transpiled_instruction in tmp_transpiled_qc.data:
                # Append the transpiled instruction to the temporary array
                new_qc_data.append(tmp_transpiled_instruction)
                # Is instruction one of which we aim to instrument?
                if tmp_transpiled_instruction.operation.name == "cx":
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
                        qubits=[tmp_transpiled_instruction.qubits[0], qubit],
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

        # Load the quantum program from the provided input file
        qc = load(filename=input_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
        self._log.debug("Loaded circuit:\n%s", lambda: qc.draw())

        # Instrument it
        GateInstrumentation(self._gates_instrumentable).apply(qc)
        # Print out instrumented circuit
        self._log.debug("Instrumented circuit:\n%s", lambda: qc.draw())

        # Write the instrumented code to the provided output file
        self._log.debug("Writting the instrumented circuit to %s", output_file_path)
        dump(qc, output_file_path)
