""" Constants Module. """

import re

PREFIX_INSTRUMENT_GATE = 'qreg_for_'
PATTERN_INSTRUMENT_GATE = re.compile('^{}([a-z]*[0-9]*)_([0-9]+)_([0-9]+)$'.format(PREFIX_INSTRUMENT_GATE))
