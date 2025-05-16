# Gate Branch Coverage (GBC)

![Python Tests](https://github.com/QBugs/gbc/actions/workflows/python-tests.yml/badge.svg)
![Python Versions](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)

[Gate Branch Coverage (GBC), a new metric](https://dl.acm.org/doi/abs/10.1145/3663531.3664753) tailored for quantum programs to measure the coverage of controlled-type gates branches.

If you use this tool for academic purposes, please cite it as:

```Bibtex
@misc{GBCV001,
  author = {Fortunato, Daniel and Campos, Jos\'{e} and Abreu, Rui},
  title = {{GBC v0.0.1}},
  year = {2025},
  publisher = {GitHub},
  url = {https://github.com/QBugs/gbc}
}
```

in case you only want to cite the paper that proposed the GBC metric, please use the following:

```Bibtex
@inproceedings{10.1145/3663531.3664753,
  author = {Fortunato, Daniel and Campos, Jos\'{e} and Abreu, Rui},
  title = {{Gate Branch Coverage: A Metric for Quantum Software Testing}},
  year = {2024},
  isbn = {9798400706738},
  publisher = {Association for Computing Machinery},
  address = {New York, NY, USA},
  url = {https://doi.org/10.1145/3663531.3664753},
  doi = {10.1145/3663531.3664753},
  booktitle = {Proceedings of the 1st ACM International Workshop on Quantum Software Engineering: The Next Evolution},
  pages = {15–18},
  numpages = {4},
  keywords = {Quantum Computing, Quantum Gate Branch Coverage, Quantum Software Testing},
  location = {Porto de Galinhas, Brazil},
  series = {QSE-NE 2024}
}
```

## Getting and building GBC

### Requirements

- [Python](https://www.python.org/) >= v3.10.0 and [`pip`](https://pypi.org/project/pip)
- [Qiskit](https://www.ibm.com/quantum/qiskit) v1.3.2
- [Qiskit Aer](https://qiskit.github.io/qiskit-aer) v0.16.1
- [NumPy](https://numpy.org) v2.2.3
- [Pandas](https://pandas.pydata.org) v2.2.3
- [pytest](https://docs.pytest.org) v8.3.5

### Get it

Get GBC's latest version from the tool's repository:

```bash
git clone https://github.com/QBugs/gbc
```

### Install it's dependencies

```bash
pip install -r requirements.txt
```

### Compile/install it

```
python setup.py install
```

then run `gbc --version` to assess whether the installation finished successfully. If so, you should see `gbc 0.0.1`.

## Command-line arguments

```
usage: gbc [-h] [--version] [--quiet] [--debug] {instrument,coverage} ...

options:
  -h, --help            show this help message and exit
  --version, -v         show program's version number and exit
  --quiet, -q           If true, quiet mode is ON. [default: false]
  --debug, -d           If true, debug mode is ON. [default: false]

Commands:
  {instrument,coverage}
    instrument          Instrument a given a quantum program (written in QASM)
    coverage            Compute the Gate Branch Coverage (GBC) metric of a given a quantum program (written in QASM) and its input state vector, if any
```

### `instrument` command

```
usage: gbc instrument [-h] --input-file INPUT_FILE --output-file OUTPUT_FILE

options:
  -h, --help            show this help message and exit
  --input-file INPUT_FILE, -i INPUT_FILE
                        Path to a quantum program (written in QASM)
  --output-file OUTPUT_FILE, -o OUTPUT_FILE
                        Path to where the instrumented quantum program will be written
```

### `coverage` command

```
usage: gbc coverage [-h] --input-file INPUT_FILE [--input-data-file INPUT_DATA_FILE] [--num-shots [NUM_SHOTS]] [--seed [SEED]] --output-file OUTPUT_FILE --output-components-file OUTPUT_COMPONENTS_FILE
                    --output-measurements-file OUTPUT_MEASUREMENTS_FILE --output-matrix-file OUTPUT_MATRIX_FILE

options:
  -h, --help            show this help message and exit
  --input-file INPUT_FILE, -i INPUT_FILE
                        Path to a quantum program (written in QASM)
  --input-data-file INPUT_DATA_FILE, -p INPUT_DATA_FILE
                        Path to a file with the input data (as a quantum circuit in QASM format) to initialize the quantum circuit (by default, the circuit is either initialized with a default input state
                        vector, i.e., |00 ··· 0⟩, or any data defined within the circuit itself)
  --num-shots [NUM_SHOTS]
                        Number of shots
  --seed [SEED]         Seed used by the simulator
  --output-file OUTPUT_FILE, -o OUTPUT_FILE
                        Path to where the coverage value will be written
  --output-components-file OUTPUT_COMPONENTS_FILE
                        Path to where the set of instrumented components will be written
  --output-measurements-file OUTPUT_MEASUREMENTS_FILE
                        Path to where the measurements will be written
  --output-matrix-file OUTPUT_MATRIX_FILE
                        Path to where the coverage matrix will be written
```

## Usage example

### Instrumentation example

Given the following example quantum program written in [QASM](https://github.com/openqasm/openqasm) (`example.qasm`):

```qasm
OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
creg c[2];
cx q[0],q[1];
measure q[0] -> c[0];
measure q[1] -> c[1];
```

one could run GBC as

```bash
gbc instrument \
  --input-file example.qasm \
  --output-file example-instrumented.qasm
```

which should produce the `example-instrumented.qasm` file with the following content:

```qasm
OPENQASM 2.0;
include "qelib1.inc";
qreg q[3];
creg c[3];
cx q[0],q[1];
cx q[0],q[2];
measure q[2] -> c[2];
measure q[0] -> c[0];
measure q[1] -> c[1];
```

### Coverage example

Given the following example quantum program written in [QASM](https://github.com/openqasm/openqasm) (`example.qasm`):

```qasm
OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
creg c[2];
cx q[0],q[1];
measure q[0] -> c[0];
measure q[1] -> c[1];
```

or the `example-instrumented.qasm` generated by gbc's `instrument` command

```qasm
OPENQASM 2.0;
include "qelib1.inc";
qreg q[3];
creg c[3];
cx q[0],q[1];
cx q[0],q[2];
measure q[2] -> c[2];
measure q[0] -> c[0];
measure q[1] -> c[1];
```

one could run GBC as

```bash
gbc coverage \
  --input-file example.qasm \
  --initialization-values-file example.csv \
  --output-file coverage.csv
```

where the `example.csv` should have the following content:

```csv
q0,q1,q2,q3
-0.9709814728188881,7.895822393995231,1.4095460539185645,-3.1088748636690364
```

i.e., as many column as `2^n` (where `n` is the number of qubits in the circuit) and one single data row.

The `coverage` command should produce the `coverage.csv` file with the following content:

```
TBA
```

## License

MIT License, see [`LICENSE.md`](LICENSE.md) for more information.
