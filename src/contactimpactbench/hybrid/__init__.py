"""Public event-resolved contact solver and independent trajectory audit."""
from cib_a5 import Model, Initial, baseline, solve, audit, patch, distributed_friction, __version__
from cib_a5.io import read_trace, write_trace, dump
__all__ = ["Model", "Initial", "baseline", "solve", "audit", "patch", "distributed_friction", "read_trace", "write_trace", "dump"]
