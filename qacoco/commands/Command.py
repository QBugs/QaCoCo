""" Command interface. """

import argparse
import logging

class Command:

    def __init__(self, name: str):
        self._name = name
        self._log = logging.getLogger(__file__)

    @property
    def name(self) -> str:
        return(self._name)

    def set_arguments(self, subparsers: argparse._SubParsersAction) -> None:
        raise Exception('Not implemented')

    def __call__(self, args: argparse.Namespace):
        raise Exception('Not implemented')

    def __str__(self) -> str:
        return(self._name)

    def __repr__(self) -> str:
        return(self._name)
