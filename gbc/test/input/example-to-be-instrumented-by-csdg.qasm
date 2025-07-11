OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
creg c[2];
gate csdg q0,q1 { p(-pi/4) q0; cx q0,q1; p(pi/4) q1; cx q0,q1; p(-pi/4) q1; }
csdg q[0], q[1];
measure q[0] -> c[0];
measure q[1] -> c[1];
