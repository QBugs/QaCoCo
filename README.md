# QaCoCo - Quantum Controlled Gate Coverage

![Python Tests](https://github.com/QBugs/QaCoCo/actions/workflows/python-tests.yml/badge.svg)
![Python Versions](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue)

QaCoCo, novel quantum-specific coverage criteria for controlled gates in quantum programs.

If you use this tool for academic purposes, please cite it as:

```Bibtex
@misc{QaCoCo001,
  author = {Fortunato, Daniel and Campos, Jos\'{e} and Abreu, Rui},
  title = {{QaCoCo v0.0.1}},
  year = {2025},
  publisher = {GitHub},
  url = {https://github.com/QBugs/QaCoCo}
}
```

in case you only want to cite the paper that proposes the novel coverage criteria and the QaCoCo tool, please use the following:

```Bibtex
@inproceedings{FortunatoQCoverageCriteria2025,
  author = {Fortunato, Daniel and Campos, Jos\'{e} and Abreu, Rui},
  title = {{Structural Coverage of Quantum Controlled Gates}},
  year = {2025},
  isbn = {??},
  publisher = {???},
  address = {???},
  url = {https://doi.org/???/???},
  doi = {???/???},
  booktitle = {???},
  pages = {??-??},
  numpages = {??},
  keywords = {Quantum Computing, Quantum Software Testing, Quantum Controlled Gate, Coverage Criteria},
  location = {???},
  series = {???}
}
```

a preliminar version of one of the coverage criteria appeared in the following paper:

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

## Getting and building QaCoCo

### Requirements

- [Python](https://www.python.org/) >= v3.10 and [`pip`](https://pypi.org/project/pip)
- [Qiskit](https://www.ibm.com/quantum/qiskit) v2.1.1
- [Qiskit Aer](https://qiskit.github.io/qiskit-aer) v0.17.1
- [NumPy](https://numpy.org) v2.2.6
- [Pandas](https://pandas.pydata.org) v2.3.1
- [pytest](https://docs.pytest.org) v8.4.1

### Get it

Get QaCoCo's latest version from the tool's repository:

```bash
git clone https://github.com/QBugs/QaCoCo
```

### Install it's dependencies

```bash
pip install -r requirements.txt
```

### Compile/install it

```
python setup.py install
```

then run `qacoco --version` to assess whether the installation finished successfully. If so, you should see `qacoco 0.0.1`.

## Command-line arguments

```
usage: qacoco [-h] [--version] [--quiet] [--debug] {instrument,coverage} ...

QaCoCo, novel quantum-specific coverage criteria for controlled gates in quantum programs.

options:
  -h, --help            show this help message and exit
  --version, -v         show program's version number and exit
  --quiet, -q           If true, quiet mode is ON. [default: false]
  --debug, -d           If true, debug mode is ON. [default: false]

Commands:
  {instrument,coverage}
    instrument          Instrument a given a quantum program (written in QASM)
    coverage            Compute the coverage of a given a quantum program (written in QASM) and its input state vector, if any
```

### `instrument` command

```
usage: qacoco instrument [-h] --input-file INPUT_FILE --output-file OUTPUT_FILE

options:
  -h, --help            show this help message and exit
  --input-file, -i INPUT_FILE
                        Path to a quantum program (written in QASM)
  --output-file, -o OUTPUT_FILE
                        Path to where the instrumented quantum program will be written (written in binary)
```

### `coverage` command

```
usage: qacoco coverage [-h] --input-file INPUT_FILE [--input-data-file INPUT_DATA_FILE] [--num-shots [NUM_SHOTS]] [--seed [SEED]] --output-file OUTPUT_FILE --output-probabilities-file OUTPUT_PROBABILITIES_FILE
                    --output-measurements-file OUTPUT_MEASUREMENTS_FILE --output-conditions-file OUTPUT_CONDITIONS_FILE

options:
  -h, --help            show this help message and exit
  --input-file, -i INPUT_FILE
                        Path to a quantum program (written in QASM)
  --input-data-file, -p INPUT_DATA_FILE
                        Path to a file with the input data (as a quantum circuit in QASM format) to initialize the quantum circuit (by default, the circuit is either initialized with a default input state
                        vector, i.e., |00 ··· 0⟩, or any data defined within the circuit itself)
  --num-shots [NUM_SHOTS]
                        Number of shots
  --seed [SEED]         Seed used by the simulator
  --output-file, -o OUTPUT_FILE
                        Path to where the coverage value will be written
  --output-probabilities-file OUTPUT_PROBABILITIES_FILE
                        Path to where the set probability values will be written
  --output-measurements-file OUTPUT_MEASUREMENTS_FILE
                        Path to where the measurements will be written
  --output-conditions-file OUTPUT_CONDITIONS_FILE
                        Path to where the condition values will be written
```

## Usage example

### Instrumentation example

Given the following example quantum program written in [QASM](https://github.com/openqasm/openqasm) (`example.qasm`):

```qasm
OPENQASM 2.0;
include "qelib1.inc";
qreg q[3];
creg c[3];
ccx q[0], q[1], q[2];
measure q[0] -> c[0];
measure q[1] -> c[1];
measure q[2] -> c[2];
```

one could run QaCoCo as

```bash
qacoco instrument \
  --input-file example.qasm \
  --output-file example-instrumented.qasm
```

which should produce the `example-instrumented.qasm` file with the following content:

```qasm
OPENQASM 2.0;
include "qelib1.inc";
qreg q[3];
qreg qreg_for_instr[1];
creg c[3];
creg reg_for_ccx_0_cx_1[1];
creg reg_for_ccx_0_cx_2[1];
creg reg_for_ccx_0_cx_3[1];
creg reg_for_ccx_0_cx_4[1];
creg reg_for_ccx_0_cx_5[1];
creg reg_for_ccx_0_cx_6[1];
u2(0,pi) q[2];
cx q[1],q[2];
cx q[1],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_1[0];
reset qreg_for_instr[0];
u1(-pi/4) q[2];
cx q[0],q[2];
cx q[0],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_2[0];
reset qreg_for_instr[0];
u1(pi/4) q[2];
cx q[1],q[2];
cx q[1],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_3[0];
reset qreg_for_instr[0];
u1(pi/4) q[1];
u1(-pi/4) q[2];
cx q[0],q[2];
cx q[0],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_4[0];
reset qreg_for_instr[0];
cx q[0],q[1];
cx q[0],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_5[0];
reset qreg_for_instr[0];
u1(pi/4) q[0];
u1(-pi/4) q[1];
cx q[0],q[1];
cx q[0],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_6[0];
reset qreg_for_instr[0];
u2(0,-3*pi/4) q[2];
measure q[0] -> c[0];
measure q[1] -> c[1];
measure q[2] -> c[2];
```

Note that the `ccx` control gate in the original program was transpiled into 6 `cx` gates and each of it was instrumented.

Also note that, e.g., the `reg_for_ccx_0_cx_1` is injected by the instrumentation and can be describe as:
- `reg_for_` is just the identified of a register that is used by the instrumentation (and later by the coverage analysis).
- `ccx_0` identifies the first `ccx` control gate in the code under analysis (line 5 in the original program).
- `cx_1` identified the first `cx` control gate in the transpiled version of the gate under instrumentation (i.e., `ccx`).

### Coverage example

Given the instrumented quantum program `example-instrumented.qasm` generated by QaCoCo's `instrument` command in the previous section:

```qasm
OPENQASM 2.0;
include "qelib1.inc";
qreg q[3];
qreg qreg_for_instr[1];
creg c[3];
creg reg_for_ccx_0_cx_1[1];
creg reg_for_ccx_0_cx_2[1];
creg reg_for_ccx_0_cx_3[1];
creg reg_for_ccx_0_cx_4[1];
creg reg_for_ccx_0_cx_5[1];
creg reg_for_ccx_0_cx_6[1];
u2(0,pi) q[2];
cx q[1],q[2];
cx q[1],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_1[0];
reset qreg_for_instr[0];
u1(-pi/4) q[2];
cx q[0],q[2];
cx q[0],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_2[0];
reset qreg_for_instr[0];
u1(pi/4) q[2];
cx q[1],q[2];
cx q[1],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_3[0];
reset qreg_for_instr[0];
u1(pi/4) q[1];
u1(-pi/4) q[2];
cx q[0],q[2];
cx q[0],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_4[0];
reset qreg_for_instr[0];
cx q[0],q[1];
cx q[0],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_5[0];
reset qreg_for_instr[0];
u1(pi/4) q[0];
u1(-pi/4) q[1];
cx q[0],q[1];
cx q[0],qreg_for_instr[0];
measure qreg_for_instr[0] -> reg_for_ccx_0_cx_6[0];
reset qreg_for_instr[0];
u2(0,-3*pi/4) q[2];
measure q[0] -> c[0];
measure q[1] -> c[1];
measure q[2] -> c[2];
```

one could run QaCoCo as

```bash
qacoco coverage \
  --input-file example-instrumented.qasm \
  --output-file example-coverage.csv \
  --output-components-file example-components.txt \
  --output-measurements-file example-measurements.txt \
  --output-matrix-file example-matrix.txt
```

The `coverage` command should produce four files:

- `example-components.txt`, the set of components (i.e., quantum control gates), one per row, used to compute coverage, e.g.:
```
ccx:0#1
ccx:0#2
ccx:0#3
ccx:0#4
ccx:0#5
ccx:0#6
```

- `example-measurements.txt`, the measurements at the end of the circuit, e.g.:
```
c c c reg_for_ccx_0_cx_1 reg_for_ccx_0_cx_2 reg_for_ccx_0_cx_3 reg_for_ccx_0_cx_4 reg_for_ccx_0_cx_5 reg_for_ccx_0_cx_6
0 0 0 0 0 0 0 0 0
```

- `example-matrix.txt`, the coverage matrix, where each rows (expect the last one) report the coverage of the component in the correspondent column. The last column is the probability of coverage reported in the other columns. For example:
```
0 0 0 0 0 0
```

- `example-coverage.csv`, the condition, decision, path coverage of the quantum program, e.g.:
```
num_covered_conditions,num_conditions,condition_coverage,num_covered_decisions,num_decisions,decision_coverage,num_covered_paths,num_paths,path_coverage
6,12,0.5,1,2,0.5,1,64,0.015625
```

In a nutshell, and given there are 6 `cx` control gates in the instrumented version (all belonging to the complex control gate `ccx` in the original program):
* 6 conditions out of 12 condition outcomes (6 `cx` gate times 2 outcomes each, `true` and `false`) are covered.
* Only one decision out of 2 decision outcomes (`true` and `false` of the `ccx` in the original program) is covered.
* Only one path out of 64 combinations of condition outcomes (2^6) is covered.

## License

MIT License, see [`LICENSE.md`](LICENSE.md) for more information.
