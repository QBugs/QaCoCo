OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
qreg qreg_for_cp_0[1];
creg c[2];
cp(-pi/2) q[0],q[1];
cx q[0],qreg_for_cp_0[0];
measure q[0] -> c[0];
measure q[1] -> c[1];
