""" Instrument command. """

import argparse
import pathlib

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit import Qubit, CircuitInstruction, Instruction
from qiskit.circuit.library import CXGate

from .Command import *
from ..util import *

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
        # Create temporary array to build the instrumented quantum circuit incrementally
        new_qc_data = []
        for i, instruction in enumerate(qc.data):
            self._log.debug(str(i) + ' ' + instruction.operation.name + ' ' + str([qc.find_bit(q).index for q in instruction.qubits]))
            # Append original gate to the temporary array
            new_qc_data.append(qc.data[i])
            # Is instruction one of which we aim to instrument?
            if instruction.operation.name == self._name:
                for j in range(len(instruction.qubits) - 1):
                    # Create new a quantum register
                    qreg_name = build_qreg_name(self._name, i, j)
                    qreg = QuantumRegister(1, qreg_name)
                    qubit = Qubit(qreg, 0)
                    # Append the new quantum register to the quantum circuit under instrumentation
                    qc.add_bits([qubit])
                    qc.add_register(qreg)
                    # Create a new CXGate for instrumentation purposes
                    new_instruction = CircuitInstruction(
                        operation=Instruction(
                            name=CXGate().name,
                            num_qubits=2,
                            num_clbits=0,
                            params=[]
                        ),
                        qubits=[instruction.qubits[j], qubit],
                        clbits=[],
                    )
                    # Append instrumented gate to the temporary array
                    new_qc_data.append(new_instruction)

        # Replace quantum circuit's gates with the temporary array which includes original and instrumented gates
        qc.data = new_qc_data

    def __str__(self) -> str:
        return(self._name)

class CX(GateInstrumentation):

    def __init__(self):
        super().__init__('cx')

class CY(GateInstrumentation):

    def __init__(self):
        super().__init__('cy')

class CZ(GateInstrumentation):

    def __init__(self):
        super().__init__('cz')

class CH(GateInstrumentation):

    def __init__(self):
        super().__init__('ch')

class CRZ(GateInstrumentation):

    def __init__(self):
        super().__init__('crz')

class CRX(GateInstrumentation):

    def __init__(self):
        super().__init__('crx')

class CRY(GateInstrumentation):

    def __init__(self):
        super().__init__('cry')

class CP(GateInstrumentation):

    def __init__(self):
        super().__init__('cp')

class CU(GateInstrumentation):

    def __init__(self):
        super().__init__('cu')

class CU1(GateInstrumentation):

    def __init__(self):
        super().__init__('cu1')

class CU3(GateInstrumentation):

    def __init__(self):
        super().__init__('cu3')

class CCX(GateInstrumentation):

    def __init__(self):
        super().__init__('ccx')

class MCX(GateInstrumentation):

    def __init__(self):
        super().__init__('mcx')

class C3SX(GateInstrumentation):

    def __init__(self):
        super().__init__('c3sx')

class C3X(GateInstrumentation):

    def __init__(self):
        super().__init__('c3x')

class C4X(GateInstrumentation):

    def __init__(self):
        super().__init__('c4x')

class CCZ(GateInstrumentation):

    def __init__(self):
        super().__init__('ccz')

class CS(GateInstrumentation):

    def __init__(self):
        super().__init__('cs')

class CSDG(GateInstrumentation):

    def __init__(self):
        super().__init__('csdg')

class CSX(GateInstrumentation):

    def __init__(self):
        super().__init__('csx')

class DCX(GateInstrumentation):

    def __init__(self):
        super().__init__('dcx')

class RC3X(GateInstrumentation):

    def __init__(self):
        super().__init__('rc3x')

class Instrument(Command):

    def __init__(self):
        super().__init__('instrument')
        self._gates_to_be_instrumented = [
            CX(), CY(), CZ(), CH(), CRZ(), CRX(), CRY(), CP(), CU(), CU1(), CU3(), CCX(), MCX(),
            C3SX(), C3X(), C4X(), CCZ(), CS(), CSDG(), CSX(), DCX(), RC3X()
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
