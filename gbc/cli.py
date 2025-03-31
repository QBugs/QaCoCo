""" Command Line Interface Module. """

import argparse
import logging
import sys

from .__version__ import __version__
from .commands import Instrument, Coverage

class LazyLogger(logging.Logger):

    # Override debug function
    def debug(self, msg, *args, **kwargs):
        if self.isEnabledFor(logging.DEBUG):
            args = [fn() if callable(fn) else fn for fn in args]
            super().debug(msg, *args, **kwargs)

def main(argv: list[str] | None = None) -> int:
    """Entry point for the CLI of the GBC tool.

    This method behaves like a standard UNIX command-line application, i.e.,
    the return value `0` signals a successful execution. Any other return value
    signals some errors.

    Args:
        argv: List of command-line arguments

    Returns:
        An integer representing the success of the program run. 0 means
        success, all non-zero exit codes indicate errors.
    """

    # Set the logger class
    logging.setLoggerClass(LazyLogger)

    # Top-level parser
    parser = argparse.ArgumentParser(prog='gbc', description='Gate Branch Coverage (GBC), a new metric tailored for quantum programs to measure the coverage of controlled-type gates branches.')
    parser.add_argument('--version', '-v', action='version', version='%(prog)s {}'.format(__version__))
    parser.add_argument('--quiet', '-q', action='store_true', help="If true, quiet mode is ON. [default: false]", required=False, default=False)
    parser.add_argument('--debug', '-d', action='store_true', help="If true, debug mode is ON. [default: false]", required=False, default=False)
    subparsers = parser.add_subparsers(title='Commands', required=True)

    # Create the parser for the 'instrument' command
    instrument: Instrument = Instrument()
    instrument.set_arguments(subparsers)

    # Create the parser for the 'coverage' command
    coverage: Coverage = Coverage()
    coverage.set_arguments(subparsers)

    # Load args
    args = parser.parse_args()
    quiet: bool = args.quiet
    debug: bool = args.debug

    logging_level: int = logging.INFO # Any info, warning, error, and critical log message
    if debug:
        logging_level = logging.DEBUG # Any debug, info, warning, error, and critical log message

    # Configure logging
    logging.basicConfig(
        level=logging_level,
        format="[%(levelname)s] [%(filename)s:%(lineno)d] [%(asctime)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    if quiet:
        logging.disable(logging.CRITICAL) # Disable the highest level which disables all under levels

    # Create a logger object
    log = logging.getLogger(__file__)
    log.debug(args)

    # Run command
    args.action(args)

    return(0)

if __name__ == "__main__":
    sys.exit(main(sys.argv))
