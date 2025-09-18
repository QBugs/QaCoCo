""" Wrapper to main() for when qacoco is invoked as module (e.g., python -m qacoco). """

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv))
