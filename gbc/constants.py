""" Constants Module. """

import re

NAME_INJECTED_CREG = 'qreg_for_instr'

PREFIX_INJECTED_CREG = 'reg_for'
PATTERN_CREG_INSTRUMENT = re.compile('^{}_([a-z0-9]+)_([0-9]+)_([a-z]*[0-9]*)_([0-9]+)$'.format(PREFIX_INJECTED_CREG))

GATE_NAME_SEPARATOR = ':'
GATE_INDEX_SEPARATOR = '#'
PATTERN_COMPONENT_NAME = re.compile('^([a-z]*[0-9]*){}[0-9]+{}[0-9]+$'.format(GATE_NAME_SEPARATOR, GATE_INDEX_SEPARATOR))
