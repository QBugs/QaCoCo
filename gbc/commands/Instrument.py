""" Instrument command. """

import argparse
import pathlib

from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS
from qiskit import QuantumCircuit, QuantumRegister
from qiskit.circuit import Qubit
from qiskit.circuit.library import *

from .Command import *

class GateInstrumentation:

    def __init__(self, name: str):
        self._name  = name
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
        raise Exception('Not implemented')

    def __str__(self) -> str:
        return(self._name)

class CX(GateInstrumentation):

    def __init__(self):
        super().__init__('controlled-Not (cx)')

    def apply(self, qc: QuantumCircuit) -> None:
        num_additions = 0
        for i, instruction in enumerate(list(qc.data)):
            self._log.debug(str(i) + ' ' + instruction.operation.name + ' ' + str([qc.find_bit(q).index for q in instruction.qubits]))
            if instruction.operation.name == "cx":
                # Create new quantum register
                qreg = QuantumRegister(1, 'qreg_for_cx_' + str(i))
                qubit = Qubit(qreg, 0)
                # Update Quantum register
                qc.add_bits([qubit])
                qc.add_register(qreg)
                # Create new CX gate in temp circuit
                new_gate = CXGate()
                temp_circuit = qc.copy_empty_like()
                temp_circuit.append(new_gate, [instruction.qubits[0], qubit])
                # Add gate to circuit
                qc.data = qc.data[:num_additions+i+1] + temp_circuit.data + qc.data[num_additions+i+1:]
                num_additions += len(temp_circuit.data)

class CY(GateInstrumentation):

    def __init__(self):
        super().__init__('controlled-Y (cy)')

    def apply(self, qc: QuantumCircuit) -> None:
        num_additions = 0
        for i, instruction in enumerate(list(qc.data)):
            self._log.debug(str(i) + ' ' + instruction.operation.name + ' ' + str([qc.find_bit(q).index for q in instruction.qubits]))
            if instruction.operation.name == "cy":
                # Create new quantum register
                qreg = QuantumRegister(1, 'qreg_for_cy_' + str(i))
                qubit = Qubit(qreg, 0)
                # Update Quantum register
                qc.add_bits([qubit])
                qc.add_register(qreg)
                # Create new CX gate in temp circuit
                new_gate = CXGate()
                temp_circuit = qc.copy_empty_like()
                temp_circuit.append(new_gate, [instruction.qubits[0], qubit])
                # Add gate to circuit
                qc.data = qc.data[:num_additions+i+1] + temp_circuit.data + qc.data[num_additions+i+1:]
                num_additions += len(temp_circuit.data)

class CZ(GateInstrumentation):

    def __init__(self):
        super().__init__('controlled-Z (cz)')

    def apply(self, qc: QuantumCircuit) -> None:
        num_additions = 0
        for i, instruction in enumerate(list(qc.data)):
            self._log.debug(str(i) + ' ' + instruction.operation.name + ' ' + str([qc.find_bit(q).index for q in instruction.qubits]))
            if instruction.operation.name == "cz":
                # Create new quantum register
                qreg = QuantumRegister(1, 'qreg_for_cz_' + str(i))
                qubit = Qubit(qreg, 0)
                # Update Quantum register
                qc.add_bits([qubit])
                qc.add_register(qreg)
                # Create new CX gate in temp circuit
                new_gate = CXGate()
                temp_circuit = qc.copy_empty_like()
                temp_circuit.append(new_gate, [instruction.qubits[0], qubit])
                # Add gate to circuit
                qc.data = qc.data[:num_additions+i+1] + temp_circuit.data + qc.data[num_additions+i+1:]
                num_additions += len(temp_circuit.data)

class CH(GateInstrumentation):

    def __init__(self):
        super().__init__('controlled-H (ch)')

    def apply(self, qc: QuantumCircuit) -> None:
        num_additions = 0
        for i, instruction in enumerate(list(qc.data)):
            self._log.debug(str(i) + ' ' + instruction.operation.name + ' ' + str([qc.find_bit(q).index for q in instruction.qubits]))
            if instruction.operation.name == "ch":
                # Create new quantum register
                qreg = QuantumRegister(1, 'qreg_for_ch_' + str(i))
                qubit = Qubit(qreg, 0)
                # Update Quantum register
                qc.add_bits([qubit])
                qc.add_register(qreg)
                # Create new CX gate in temp circuit
                new_gate = CXGate()
                temp_circuit = qc.copy_empty_like()
                temp_circuit.append(new_gate, [instruction.qubits[0], qubit])
                # Add gate to circuit
                qc.data = qc.data[:num_additions+i+1] + temp_circuit.data + qc.data[num_additions+i+1:]
                num_additions += len(temp_circuit.data)

class CRZ(GateInstrumentation):

    def __init__(self):
        super().__init__('controlled-r-z (crz)')

    def apply(self, qc: QuantumCircuit) -> None:
        num_additions = 0
        for i, instruction in enumerate(list(qc.data)):
            self._log.debug(str(i) + ' ' + instruction.operation.name + ' ' + str([qc.find_bit(q).index for q in instruction.qubits]))
            if instruction.operation.name == "crz":
                # Create new quantum register
                qreg = QuantumRegister(1, 'qreg_for_crz_' + str(i))
                qubit = Qubit(qreg, 0)
                # Update Quantum register
                qc.add_bits([qubit])
                qc.add_register(qreg)
                # Create new CX gate in temp circuit
                new_gate = CXGate()
                temp_circuit = qc.copy_empty_like()
                temp_circuit.append(new_gate, [instruction.qubits[0], qubit])
                # Add gate to circuit
                qc.data = qc.data[:num_additions+i+1] + temp_circuit.data + qc.data[num_additions+i+1:]
                num_additions += len(temp_circuit.data)

class CRX(GateInstrumentation):

    def __init__(self):
        super().__init__('controlled-r-x (crx)')

    def apply(self, qc: QuantumCircuit) -> None:
        num_additions = 0
        for i, instruction in enumerate(list(qc.data)):
            self._log.debug(str(i) + ' ' + instruction.operation.name + ' ' + str([qc.find_bit(q).index for q in instruction.qubits]))
            if instruction.operation.name == "crx":
                # Create new quantum register
                qreg = QuantumRegister(1, 'qreg_for_crx_' + str(i))
                qubit = Qubit(qreg, 0)
                # Update Quantum register
                qc.add_bits([qubit])
                qc.add_register(qreg)
                # Create new CX gate in temp circuit
                new_gate = CXGate()
                temp_circuit = qc.copy_empty_like()
                temp_circuit.append(new_gate, [instruction.qubits[0], qubit])
                # Add gate to circuit
                qc.data = qc.data[:num_additions+i+1] + temp_circuit.data + qc.data[num_additions+i+1:]
                num_additions += len(temp_circuit.data)

class CRY(GateInstrumentation):

    def __init__(self):
        super().__init__('controlled-r-y (cry)')

    def apply(self, qc: QuantumCircuit) -> None:
        num_additions = 0
        for i, instruction in enumerate(list(qc.data)):
            self._log.debug(str(i) + ' ' + instruction.operation.name + ' ' + str([qc.find_bit(q).index for q in instruction.qubits]))
            if instruction.operation.name == "cry":
                # Create new quantum register
                qreg = QuantumRegister(1, 'qreg_for_cry_' + str(i))
                qubit = Qubit(qreg, 0)
                # Update Quantum register
                qc.add_bits([qubit])
                qc.add_register(qreg)
                # Create new CX gate in temp circuit
                new_gate = CXGate()
                temp_circuit = qc.copy_empty_like()
                temp_circuit.append(new_gate, [instruction.qubits[0], qubit])
                # Add gate to circuit
                qc.data = qc.data[:num_additions+i+1] + temp_circuit.data + qc.data[num_additions+i+1:]
                num_additions += len(temp_circuit.data)

class CP(GateInstrumentation):

    def __init__(self):
        super().__init__('controlled-p (cp)')

    def apply(self, qc: QuantumCircuit) -> None:
        num_additions = 0
        for i, instruction in enumerate(list(qc.data)):
            self._log.debug(str(i) + ' ' + instruction.operation.name + ' ' + str([qc.find_bit(q).index for q in instruction.qubits]))
            if instruction.operation.name == "cp":
                # Create new quantum register
                qreg = QuantumRegister(1, 'qreg_for_cp_' + str(i))
                qubit = Qubit(qreg, 0)
                # Update Quantum register
                qc.add_bits([qubit])
                qc.add_register(qreg)
                # Create new CX gate in temp circuit
                new_gate = CXGate()
                temp_circuit = qc.copy_empty_like()
                temp_circuit.append(new_gate, [instruction.qubits[0], qubit])
                # Add gate to circuit
                qc.data = qc.data[:num_additions+i+1] + temp_circuit.data + qc.data[num_additions+i+1:]
                num_additions += len(temp_circuit.data)

class CU(GateInstrumentation):

    def __init__(self):
        super().__init__('controlled-u (cu)')

    def apply(self, qc: QuantumCircuit) -> QuantumCircuit:
        # TODO
        pass

class Instrument(Command):

    def __init__(self):
        super().__init__('instrument')
        self._gates_to_be_instrumented = [
            CX(), CY(), CZ(), CH(), CRZ(), CRX(), CRY(), CP(), CU()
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
