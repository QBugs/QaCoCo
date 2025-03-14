""" Wrapper to main() for when gbc is invoked as module (e.g., python -m gbc). """

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv))
