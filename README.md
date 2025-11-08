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
    instrument          Instrument a given a quantum program (written in OpenQASM)
    coverage            Compute the coverage of a given a quantum program (written in QASM) and its input state vector, if any
```

### `instrument` command

```
usage: qacoco instrument [-h] --input-file INPUT_FILE --output-file OUTPUT_FILE

options:
  -h, --help            show this help message and exit
  --input-file, -i INPUT_FILE
                        Path to a quantum program (written in OpenQASM)
  --output-file, -o OUTPUT_FILE
                        Path to where the instrumented quantum program will be serialized
```

### `coverage` command

```
usage: qacoco coverage [-h] --input-file INPUT_FILE [--input-data-file INPUT_DATA_FILE] [--num-shots [NUM_SHOTS]] [--seed [SEED]] --output-file OUTPUT_FILE
                       --output-measurements-file OUTPUT_MEASUREMENTS_FILE --output-expectation-values-file OUTPUT_EXPECTATION_VALUES_FILE --output-probabilities-file OUTPUT_PROBABILITIES_FILE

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
  --output-measurements-file OUTPUT_MEASUREMENTS_FILE
                        Path to where the measurements and counts will be written
  --output-expectation-values-file OUTPUT_EXPECTATION_VALUES_FILE
                        Path to where the expectation values computed by save_expectation_value will be written
  --output-probabilities-file OUTPUT_PROBABILITIES_FILE
                        Path to where the probabilities values computed by save_probabilities will be written
```

## Usage example

### Instrumentation example

Given the following example quantum program written in [QASM](https://github.com/openqasm/openqasm) (`example.qasm`):

```qasm
OPENQASM 2.0;
include "qelib1.inc";
qreg q[3];
creg c[1];
h q[0];
cswap q[0],q[1],q[2];
h q[0];
measure q[0] -> c[0];
```

which in Python/Qiskit would be:

```python
from qiskit import QuantumCircuit
qc = QuantumCircuit(3, 1)
qc.h([0])
qc.cswap([0], [1], [2])
qc.h([0])
qc.measure([0], [0])
```

and its correspondent transpilation, i.e., decomposition of the `cswap` controlled gate into QE hardware primitives:

```python
+ from math import pi
  from qiskit import QuantumCircuit
  qc = QuantumCircuit(3, 3)
  qc.h([0])
- qc.cswap([0], [1], [2])
+ qc.u(pi/2, pi/2, -pi/2, [1])
+ qc.u(pi/2, 0.0, 0.10, [2])
+ qc.cx([1], [2])
+ qc.u(pi/2, -pi/2, pi/2, [1])
+ qc.u(1.47, -3*pi/4, pi/2, [2])
+ qc.cx([0], [2])
+ qc.p(pi/4, [2])
+ qc.cx([1], [2])
+ qc.p(pi/4, [1])
+ qc.p(-pi/4, [2])
+ qc.cx([0], [2])
+ qc.cx([0], [1])
+ qc.p(pi/4, [0])
+ qc.p(-pi/4, [1])
+ qc.cx([0], [1])
+ qc.u(pi/2, 0.0, -3*pi/4, [2])
+ qc.cx([2], [1])
  qc.h([0])
  qc.measure([0], [0])
```

Note that the `cswap` control gate in the original program was transpiled into 7 `cx` gates.

One could run QaCoCo as:

```bash
qacoco instrument \
  --input-file example.qasm \
  --output-file example-instrumented.ser
```

which should produce a binary file (`example-instrumented.ser` with the instrumented version of the transpiled program). Although there is no human readable representation of the `example-instrumented.ser` file because it is a binary file, the following shows the code injected by QaCoCo's instrumentation:

```python
from math import pi
from qiskit import QuantumCircuit
+ from qiskit_aer import AerSimulator
+ from qiskit.quantum_info import Pauli
+ z = Pauli('Z')
qc = QuantumCircuit(3, 3)
qc.h([0])
qc.u(pi/2, pi/2, -pi/2, [1])
qc.u(pi/2, 0.0, 0.10, [2])
qc.cx([1], [2])
+ qc.save_expectation_value(z, [1], 'cswap_1_cx_1_value')
+ qc.save_probabilities([1], 'cswap_1_cx_1_probability')
qc.u(pi/2, -pi/2, pi/2, [1])
qc.u(1.47, -3*pi/4, pi/2, [2])
qc.cx([0], [2])
+ qc.save_expectation_value(z, [0], 'cswap_1_cx_2_value')
+ qc.save_probabilities([0], 'cswap_1_cx_2_probability')
qc.p(pi/4, [2])
qc.cx([1], [2])
+ qc.save_expectation_value(z, [1], 'cswap_1_cx_3_value')
+ qc.save_probabilities([1], 'cswap_1_cx_3_probability')
qc.p(pi/4, [1])
qc.p(-pi/4, [2])
qc.cx([0], [2])
+ qc.save_expectation_value(z, [0], 'cswap_1_cx_4_value')
+ qc.save_probabilities([0], 'cswap_1_cx_4_probability')
qc.cx([0], [1])
+ qc.save_expectation_value(z, [0], 'cswap_1_cx_5_value')
+ qc.save_probabilities([0], 'cswap_1_cx_5_probability')
qc.p(pi/4, [0])
qc.p(-pi/4, [1])
qc.cx([0], [1])
+ qc.save_expectation_value(z, [0], 'cswap_1_cx_6_value')
+ qc.save_probabilities([0], 'cswap_1_cx_6_probability')
qc.u(pi/2, 0.0, -3*pi/4, [2])
qc.cx([2], [1])
+ qc.save_expectation_value(z, [2], 'cswap_1_cx_7_value')
+ qc.save_probabilities([2], 'cswap_1_cx_7_probability')
+ qc.save_expectation_value(z, [0], 'cswap_1_value_1')
+ qc.save_probabilities([0], 'cswap_1_probability_1')
qc.h([0])
qc.measure([0], [0])
```

- [`save_expectation_value`](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.library.save_expectation_value.html) which computes and stores the expectation value of one or more operators with respect to the quantum state during a simulation. It  takes as input the operator (e.g., `Pauli('Z')`), the list of qubits the operator acts on, and a unique label name for later retrieving the stored result. ⟨Z⟩ ranges from −1.0 to +1.0 whereas −1.0 means the control qubit of the controlled gate is certainly in the |1⟩ state at that point in the circuit; and +1.0 means the control qubit is certainly in the |0⟩ state.

The format of the label used in `save_expectation_value` is: `<name of the control gate in the non-transpiled program>_<its index>_cx_<cx index>_value`.

- [`save_probabilities`](https://qiskit.github.io/qiskit-aer/stubs/qiskit_aer.library.save_probabilities.html) which computes and stores measurement outcome probabilities vector of one or more operators with respect to the quantum state during a simulation. It takes as input the list of qubits the operator acts on and a unique label name for retrieving the stored result.

The format of the label used in `save_probabilities` is: `<name of the control gate in the non-transpiled program>_<its index>_probability_<control qubit index>`.

### Coverage example

Given the instrumented quantum program `example-instrumented.ser` generated by QaCoCo's `instrument` command in the previous section one could run QaCoCo's coverage command as:

```bash
qacoco coverage \
  --input-file example-instrumented.ser \
  --output-file example-coverage.csv \
  --output-measurements-file example-measurements.txt \
  --output-expectation-values-file example-expectation-values.txt \
  --output-probabilities-file example-probabilities.txt
```

The `coverage` command should produce four files:

- `example-measurements.txt`, the measurements and their respective counts computed by the quantum simulator, e.g.:

```
measurement,count
0x0,10
```

- `example-expectation-values.txt`, the expectation values computed by `save_expectation_value`, e.g.,

```
label,value
cswap_2_value_1,-4.930380657631324e-32
cswap_2_cx_7_value,0.9999999999999998
cswap_2_cx_6_value,2.7755575615628914e-17
cswap_2_cx_5_value,2.7755575615628914e-17
cswap_2_cx_4_value,2.7755575615628914e-17
cswap_2_cx_3_value,0.9999999999999998
cswap_2_cx_2_value,-6.763438352148367e-33
cswap_2_cx_1_value,2.220446049250313e-16
```

- `example-probabilities.txt`, the expectation values computed by `save_probabilities`, e.g.,

```
label,probability_outcome_a,probability_outcome_b
cswap_2_probability_1,0.4999999999999999,0.4999999999999999
cswap_2_cx_7_probability,0.9999999999999998,2.1141587767765856e-31
cswap_2_cx_5_probability,0.4999999999999999,0.4999999999999999
cswap_2_cx_6_probability,0.4999999999999999,0.4999999999999999
cswap_2_cx_1_probability,0.5000000000000001,0.4999999999999999
cswap_2_cx_4_probability,0.4999999999999999,0.4999999999999999
cswap_2_cx_3_probability,0.9999999999999998,1.6075351100732953e-32
cswap_2_cx_2_probability,0.4999999999999999,0.4999999999999999
```

- `example-coverage.csv`, the condition, decision, path coverage of the quantum program, e.g.:

```
num_covered_conditions,num_conditions,condition_coverage,jain_cc_index,num_covered_decisions,num_decisions,decision_coverage,jain_dc_index,num_covered_paths,num_paths,path_coverage, jain_pc_index
12,14,0.8571428571428571,0.7777777777777779,2,2,1.0,1.0,32,128,0.25,0.25
```

In a nutshell, and given there are 7 `cx` control gates in the instrumented version (all belonging to the complex control gate `cswap` in the original program):
* 12 out of 14 condition outcomes (7 `cx` gates times 2 outcomes each, `true` and `false`) are covered.
* 2 out of 2 decision outcomes (`true` and `false` of the `cswap` in the original program) are covered.
* 32 paths out of 128 combinations of condition outcomes (2^7) are covered.

## License

MIT License, see [`LICENSE.md`](LICENSE.md) for more information.
