""" Instrument command. """

import argparse
import pathlib

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit import Qubit
from qiskit.circuit.library import CXGate

from .Command import *

class GateInstrumentation:

    def __init__(self, name: str):
        self._name = name
        self._log = logging.getLogger(__file__)

    @property
    def name(self) -> str:
        return(self._name)

    @property
    def index(self) -> int:
        return(self.index)

    """
    :param qc: QuantumCircuit object to apply the instrumentation.
    :return: None. The circuit is modified in place.
    """
    def apply(self, qc: QuantumCircuit) -> None:
        num_additions = 0
        for i, instruction in enumerate(list(qc.data)):
            self._log.debug(str(i) + ' ' + instruction.operation.name + ' ' + str([qc.find_bit(q).index for q in instruction.qubits]))
            if instruction.operation.name == self._name:
                for j in range(len(instruction.qubits) - 1):
                    # Create new a quantum register
                    if len(instruction.qubits) > 2:
                        qreg = QuantumRegister(1, 'qreg_for_' + self._name + '_' + str(i) + '_' + str(j))
                    else:
                        qreg = QuantumRegister(1, 'qreg_for_' + self._name + '_' + str(i))
                    qubit = Qubit(qreg, 0)
                    # Append the new quantum register to the quantum circuit under instrumentation
                    qc.add_bits([qubit])
                    qc.add_register(qreg)
                    # Create a temporary copy of the quantum circuit under instrumentation
                    temp_circuit = qc.copy_empty_like()
                    # Create and append a new CX gate in the temporary circuit
                    temp_circuit.append(CXGate(), [instruction.qubits[j], qubit])
                    # Inject the temporary circuit in the quantum circuit under instrumentation
                    qc.data = qc.data[:num_additions+i+1] + temp_circuit.data + qc.data[num_additions+i+1:]
                    num_additions += len(temp_circuit.data)

    def __str__(self) -> str:
        return(self._name)

class CX(GateInstrumentation):

    def __init__(self):
        super().__init__('cx')

    def apply(self, qc: QuantumCircuit) -> None:
        super().apply(qc)

class CY(GateInstrumentation):

    def __init__(self):
        super().__init__('cy')

    def apply(self, qc: QuantumCircuit) -> None:
        super().apply(qc)

class CZ(GateInstrumentation):

    def __init__(self):
        super().__init__('cz')

    def apply(self, qc: QuantumCircuit) -> None:
        super().apply(qc)

class CH(GateInstrumentation):

    def __init__(self):
        super().__init__('ch')

    def apply(self, qc: QuantumCircuit) -> None:
        super().apply(qc)

class CRZ(GateInstrumentation):

    def __init__(self):
        super().__init__('crz')

    def apply(self, qc: QuantumCircuit) -> None:
        super().apply(qc)

class CRX(GateInstrumentation):

    def __init__(self):
        super().__init__('crx')

    def apply(self, qc: QuantumCircuit) -> None:
        super().apply(qc)

class CRY(GateInstrumentation):

    def __init__(self):
        super().__init__('cry')

    def apply(self, qc: QuantumCircuit) -> None:
        super().apply(qc)

class CP(GateInstrumentation):

    def __init__(self):
        super().__init__('cp')

    def apply(self, qc: QuantumCircuit) -> None:
        super().apply(qc)

# Deprecated, replaced by CP gate
class CU1(GateInstrumentation):

    def __init__(self):
        super().__init__('cu1')

    def apply(self, qc: QuantumCircuit) -> None:
        super().apply(qc)

class CCX(GateInstrumentation):

    def __init__(self):
        super().__init__('ccx')

    def apply(self, qc: QuantumCircuit) -> None:
        super().apply(qc)

class Instrument(Command):

    def __init__(self):
        super().__init__('instrument')
        self._gates_to_be_instrumented = [
            CX(), CY(), CZ(), CH(), CRZ(), CRX(), CRY(), CP(), CU1(), CCX()
        ]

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
        self._log.debug(f"Executing {self}")

        # Parse arguments
        input_file_path: str = args.input_file.as_posix()
        output_file_path: str = args.output_file.as_posix()

        # Load the quantum program from the provided input file
        qc = load(filename=input_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
        self._log.debug(f"Loaded circuit:\n{qc.draw()}")

        for gate_to_be_instrumented in self._gates_to_be_instrumented:
            self._log.debug(f"Instrumenting {gate_to_be_instrumented} gate")
            gate_to_be_instrumented.apply(qc)
            self._log.debug(f"Instrumented circuit:\n{qc.draw()}")

        # Write the instrumented code to the provided output file
        self._log.debug(f"Writting the instrumented circuit to {output_file_path}")
        dump(qc, output_file_path)
