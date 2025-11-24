# -*- coding: utf-8 -*-

import os
import sys
from setuptools import setup, find_packages

# Check Python version
if sys.version_info[0] != 3 and sys.version_info[1] < 10:
    print('QaCoCo requires Python >= v3.10.0!')
    sys.exit()

dir = os.path.dirname(os.path.abspath(__file__))
version = {}
with open(os.path.join(dir, "qacoco", "__version__.py")) as fp:
    exec(fp.read(), version)

with open('requirements.txt') as f:
    requirements = f.read().splitlines()

with open('README.md') as f:
    long_description = f.read()

setup(
    name='qacoco',
    version=version["__version__"],
    python_requires='>=3.10.0',
    description='QaCoCo, novel quantum-specific coverage criteria for controlled gates in quantum programs.',
    long_description=long_description,
    author='Daniel Fortunato, José Campos, Rui Abreu',
    author_email='dani.fortuna97@gmail.com',
    url='https://github.com/QBugs/QaCoCo',
    download_url='https://github.com/QBugs/QaCoCo',
    packages=['qacoco', 'qacoco.commands', 'qacoco.model', 'qacoco.coverage'],
    entry_points={
        "console_scripts": ['qacoco = qacoco.cli:main']
    },
    install_requires=requirements,
    classifiers=[
        'Programming Language :: Python :: 3.13.1',
        'Environment :: Console',
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'Topic :: Software Development :: Build Tools',
    ],
)