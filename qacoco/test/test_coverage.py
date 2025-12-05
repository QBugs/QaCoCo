import os
import sys
from pathlib import Path
import tempfile
import pytest
import csv

from qacoco.cli import main

def is_file_nonempty(path):
    return path.is_file() and path.stat().st_size > 0

TEST_SCRIPT_DIR: Path      = Path(os.path.dirname(os.path.realpath(__file__)))
CLI_SCRIPT_FILE_PATH: Path = Path(os.path.join(TEST_SCRIPT_DIR, '..', 'cli.py'))
assert is_file_nonempty(CLI_SCRIPT_FILE_PATH) == True

def template(monkeypatch, input: str,
   expected_num_covered_conditions: int, expected_num_conditions: int, expected_jain_cc_index: float,
   expected_num_covered_decisions: int, expected_num_decisions: int, expected_jain_dc_index: float,
   expected_num_covered_paths: int, expected_num_paths: int, expected_jain_pc_index: float):

    # Create temporary files
    tmp_output_file: Path = Path(tempfile.NamedTemporaryFile().name)
    tmp_measurements_file: Path = Path(tempfile.NamedTemporaryFile().name)
    tmp_expectation_values_file: Path = Path(tempfile.NamedTemporaryFile().name)

    try:
        # Simulate args
        monkeypatch.setattr(sys, 'argv', [CLI_SCRIPT_FILE_PATH,
            'coverage',
            '--input-file', os.path.join(TEST_SCRIPT_DIR, 'output', input),
            '--output-file', str(tmp_output_file),
            '--output-measurements-file', str(tmp_measurements_file),
            '--output-expectation-values-file', str(tmp_expectation_values_file)
        ])

        # Run coverage
        main(sys.argv)

        # Assert automatically generated files
        assert is_file_nonempty(tmp_output_file) == True
        assert is_file_nonempty(tmp_measurements_file) == True
        assert is_file_nonempty(tmp_expectation_values_file) == True

        # Assert computed coverage values
        with tmp_output_file.open() as f:
            reader = csv.reader(f)
            next(reader)  # Skip header
            num_covered_conditions, num_conditions, condition_coverage, jain_cc_index, num_covered_decisions, num_decisions, decision_coverage, jain_dc_index, num_covered_paths, num_paths, path_coverage, jain_pc_index = next(reader)
            assert int(num_covered_conditions) == expected_num_covered_conditions
            assert int(num_conditions)         == expected_num_conditions
            assert float(condition_coverage)   == int(num_covered_conditions) / int(num_conditions)
            assert float(jain_cc_index)        == pytest.approx(expected_jain_cc_index, abs=1e-02)
            assert int(num_covered_decisions)  == expected_num_covered_decisions
            assert int(num_decisions)          == expected_num_decisions
            assert float(decision_coverage)    == int(num_covered_decisions) / int(num_decisions)
            assert float(jain_dc_index)        == pytest.approx(expected_jain_dc_index, abs=1e-02)
            if expected_num_covered_paths != None:
                assert int(num_covered_paths) == expected_num_covered_paths
            if expected_num_paths != None:
                assert int(num_paths) == expected_num_paths
            if expected_num_covered_paths != None and expected_num_paths != None:
                assert float(path_coverage) == int(num_covered_paths) / int(num_paths)
            if expected_jain_pc_index != None:
                assert float(jain_pc_index) == pytest.approx(expected_jain_pc_index, abs=1e-02)
    finally:
        # Remove temporary files
        for tmp_file in [tmp_output_file, tmp_measurements_file, tmp_expectation_values_file]:
            tmp_file.unlink(missing_ok=True)

def test_cx_coverage(monkeypatch):
    template(monkeypatch, 'example-instrumented-by-cx.ser', 1, 2, 0.5, 1, 2, 0.5, 1, 2, 0.5)

def test_ccx_coverage(monkeypatch):
    template(monkeypatch, 'example-instrumented-by-ccx.ser', 6, 12, 0.5, 1, 2, 0.50, 1, 64, 0.015625)

def test_cswap_paper_coverage(monkeypatch):
    template(monkeypatch, 'example-instrumented-by-cswap-paper.ser', 12, 14, 0.77, 2, 2, 1, 32, 128, 0.25)

def test_ccx_ccx_coverage(monkeypatch):
    template(monkeypatch, 'example-instrumented-by-ccx-ccx.ser', 12, 24, 0.5, 2, 4, 0.5, 1, 4096, 0.000244140625)

def test_ae_indep_qiskit_11_coverage(monkeypatch):
    template(monkeypatch, 'ae_indep_qiskit_11.ser', 220, 220, 1, 130, 130, 1, 1298074214633706907132624082305024, 1298074214633706907132624082305024, 1.0)

def test_qftentangled_indep_qiskit_8_coverage(monkeypatch):
    template(monkeypatch, 'qftentangled_indep_qiskit_8.ser', 126, 126, 1, 70, 70, 1, 9223372036854775808, 9223372036854775808, 1.0)

def test_random_indep_qiskit_4_coverage(monkeypatch):
    template(monkeypatch, 'random_indep_qiskit_4.ser', 43, 48, 0.7650363976609575, 28, 32, 0.7322114951352365, 524288, 16777216, 0.003926358366670949)

def test_vqe_indep_qiskit_5(monkeypatch):
    template(monkeypatch, 'vqe_indep_qiskit_5.ser', 15, 16, 0.7080157313577797, 15, 16, 0.7080157313577797, 128, 256, 0.0839251700537015)

def test_vqe_indep_qiskit_7(monkeypatch):
    template(monkeypatch, 'vqe_indep_qiskit_7.ser', 22, 24, 0.6840348558442828, 22, 24, 0.6840348558442828, 1024, 4096, 0.01956743080103307)

def test_vqe_indep_qiskit_14(monkeypatch):
    template(monkeypatch, 'vqe_indep_qiskit_14.ser', 47, 52, 0.7080157313577797, 47, 52, 0.7080157313577797, 2097152, 67108864, 0.0005786043411382957)

def test_vqe_indep_qiskit_10(monkeypatch):
    template(monkeypatch, 'vqe_indep_qiskit_10.ser', 31, 36, 0.6909276228441675, 31, 36, 0.6909276228441675, 8192, 262144, 0.0029816206848624262)

def test_grover_v_chain_indep_qiskit_7(monkeypatch):
    template(monkeypatch, 'grover-v-chain_indep_qiskit_7.ser', 880, 880, 0.8785472310742956, 528, 528, 0.8692429061631349, 2839213766779714416208296124562517712318911565184836172974571090549372219192960637992933791850638927971728600024477257552869537611776, 2839213766779714416208296124562517712318911565184836172974571090549372219192960637992933791850638927971728600024477257552869537611776, 4.004295766174116e-20)

def test_grover_v_chain_indep_qiskit_9(monkeypatch):
    template(monkeypatch, 'grover-v-chain_indep_qiskit_9.ser', 2544, 2544, 0.9047752975024843, 1584, 1584, 0.9122132248856375, None, None, None)

def test_grover_v_chain_indep_qiskit_11(monkeypatch):
    template(monkeypatch, 'grover-v-chain_indep_qiskit_11.ser', 6560, 6560, 0.9338653755140325, 4192, 4192, 0.9446372444989485, None, None, None)

def test_grover_v_chain_indep_qiskit_13(monkeypatch):
    template(monkeypatch, 'grover-v-chain_indep_qiskit_13.ser', 19200, 19200, 0.9575496251490649, 12480, 12480, 0.9667666606646429, None, None, None)

def test_grover_v_chain_indep_qiskit_15(monkeypatch):
    template(monkeypatch, 'grover-v-chain_indep_qiskit_15.ser', 53502, 53516, 0.9741790169330595, 35156, 35156, 0.9807785422114216, None, None, None)

def test_test_grover_v_chain_indep_qiskit_17(monkeypatch):
    template(monkeypatch, 'grover-v-chain_indep_qiskit_17.ser', 155752, 155800, 0.9807785422114216, 103000, 103000, 0.9891805824719695, None, None, None)

def test_grover_noancilla_indep_qiskit_6(monkeypatch):
    template(monkeypatch, 'grover-noancilla_indep_qiskit_6.ser', 1024, 1024, 0.772304950472053, 704, 704, 0.7726005843248592, None, None, None)

def test_grover_noancilla_indep_qiskit_9(monkeypatch):
    template(monkeypatch, 'grover-noancilla_indep_qiskit_9.ser', 27456, 27456, 0.7426448633966978, 18288, 18288, 0.7426452535829048, None, None, None)

def test_qwalk_noancilla_indep_qiskit_7_coverage(monkeypatch):
    template(monkeypatch, 'qwalk-noancilla_indep_qiskit_7.ser', 3454, 4044, 0.7321776128185398, 2318, 2748, 0.7223354032107684, 118837577685398727027621620820150347781418698055648421827960597679050161590687763114543532190858894802912136178436075010321661762048067240053863588532825793202844565193285879767770539781303071095061684918514170150329008600025923687243545812143162188257424339366575299587506894617232596153146498245967631950322371635396794988087045590833840649666690807994557178487609583635428623894758683651690278106072866904302887275945030420791296, 481560916771158684800786922703235625631274322714142263414417884163925873322306437689024231009526751394401758326916367106052034484602375642882110959089521812209947069992139877256008949136579813164413834190131240610432508865633901300457687591589632190325582710683886781973951695733384278544896131740867054246692573031629150247882082682647773168904426336814855367810693467547461780797071163567159452928068892906992787178135839959347223507647240845924670958716173279750751341651541295792537288393481542519773223140547524361834615428274169543954961376881442030303829940191406452725012875774576546969913778507874304, 2.75495671302172e-236)