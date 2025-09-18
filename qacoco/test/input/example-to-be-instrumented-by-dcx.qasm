OPENQASM 2.0;
include "qelib1.inc";
qreg q[3];
creg c[3];
gate dcx q0,q1 { cx q0,q1; cx q1,q0; }
dcx q[0], q[1];
measure q[0] -> c[0];
measure q[1] -> c[1];
measure q[2] -> c[2];
