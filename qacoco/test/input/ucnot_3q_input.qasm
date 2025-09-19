OPENQASM 2.0;
include "qelib1.inc";
qreg q0[3];
creg c0[3];
h q0[2];
crz(3) q0[0],q0[1];
crx(5) q0[1],q0[0];
s q0[0];
