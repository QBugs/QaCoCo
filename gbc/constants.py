""" Constants Module. """

import re

PREFIX_INSTRUMENT_GATE = 'qreg_for_'
PATTERN_INSTRUMENT_GATE = re.compile('^{}([a-z]*[0-9]*)_([0-9]+)_([0-9]+)$'.format(PREFIX_INSTRUMENT_GATE))

GATE_NAME_SEPARATOR = ':'
GATE_INDEX_SEPARATOR = '#'
PATTERN_COMPONENT_NAME = re.compile('^([a-z]*[0-9]*){}[0-9]+{}[0-9]+$'.format(GATE_NAME_SEPARATOR, GATE_INDEX_SEPARATOR))
