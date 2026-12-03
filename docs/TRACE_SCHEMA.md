# Trace contract

The complete single-impact CSV has the columns `t,mode,event,delta,vx,vy,vz,w1,w2,w3,x1,x2,z1,z2,g1,g2,N,Fx,Fy,M,D_event,D_patch`. See HYBRID_API.md for units. Every numeric entry must be finite. Required columns must exist; extra columns are not used. JSON metadata describes the Model and its event policy; unknown metadata keys are not used. No general schema migration is provided.

Start at touch with vz<0 and no initial storage. K reserves D_patch=0 exactly and requires norm(x_initial)<=1e-10 m. D forbids memory and reset power/budget subject to audit tolerances. Geometry: -1e-10 m<=delta<=R in supplied records. Exactly one contact-to-free event is represented by adjacent pre/post rows at equal time; all other intervals increase in time. Include a subsequent free record. No work is integrated across the jump.

`read_trace` and `write_trace` implement the public CSV helpers. API audit raises ValueError for invalid schema/scope, or ReferenceConvergenceError if an independent D reference cannot be established. CLI returns 2 for these cases, 1 for residual failure, 0 for pass. Inspect the exit status, not an old output JSON left from a prior execution.
