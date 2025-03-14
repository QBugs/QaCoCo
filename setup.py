# -*- coding: utf-8 -*-

import os
import sys
from setuptools import setup, find_packages

# Check Python version
if sys.version_info[0] != 3 and sys.version_info[1] != 13 and sys.version_info[2] != 1:
    print('GBC requires Python 3.13.1!')
    sys.exit()

dir = os.path.dirname(os.path.abspath(__file__))
version = {}
with open(os.path.join(dir, "gbc", "__version__.py")) as fp:
    exec(fp.read(), version)

with open('requirements.txt') as f:
    requirements = f.read().splitlines()

with open('README.md') as f:
    long_description = f.read()

setup(
    name='gbc',
    version=version["__version__"],
    python_requires='==3.13.1',
    description='GBC, a new metric tailored for quantum programs to measure the coverage of controlled-type gates branches.',
    long_description=long_description,
    author='Daniel Fortunato, José Campos, Rui Abreu',
    author_email='dani.fortuna97@gmail.com',
    url='https://github.com/QBugs/gbc',
    download_url='https://github.com/QBugs/gbc',
    packages=['gbc', 'gbc.commands'],
    entry_points={
        "console_scripts": ['gbc = gbc.cli:main']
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