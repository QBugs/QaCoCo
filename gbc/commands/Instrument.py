""" Instrument command. """

import argparse
import pathlib
from qiskit.qasm2 import load, dump, LEGACY_CUSTOM_INSTRUCTIONS

from .Command import *

class Instrument(Command):

    def __init__(self):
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
        self._log.debug(f"Executing {self}")

        # Parse arguments
        input_file_path: str = args.input_file.as_posix()
        output_file_path: str = args.output_file.as_posix()

        # Load the quantum program from the provided input file
        qc = load(filename=input_file_path, custom_instructions=LEGACY_CUSTOM_INSTRUCTIONS)
        self._log.debug(f"Loaded circuit:\n{qc.draw()}")

        mutated_qc = qc # TODO: instrument qc
        self._log.debug(f"Mutated circuit:\n{mutated_qc.draw()}")

        # Write the instrumented code to the provided output file
        self._log.debug(f"Writting the mutated circuit to {output_file_path}")
        dump(mutated_qc, output_file_path)
