# Mathematical formulation

SI units. Single sphere with scalar inertia I, fixed plane, no external loads; two *alternative* tangential closures. Position is represented by indentation d, with normal approach velocity vz < 0. Translational and angular velocities are v and w. In contact, d' = -vz, m v' = (Fx,Fy,N), I w' = (R Fy,-R Fx,M). Tangential slip s = (vx-R w2, vy+R w1). Effective disk radius a = sqrt(2 R d). Geometry: 0 <= d <= R.

Normal elastic force f = 2 pi R P d (A) or pi P (2 R d-d^2) (B). N = max(0,f-cn d vz). Elastic energy U = pi R P d^2 (A), or pi P (R d^2-d^3/3) (B). P is prescribed pressure, not a solved shell field. Geometrical lift-off at d=0 during unloading is the supported event; premature loss of force is outside scope.

## K: Kelvin-memory closure

Internal displacement x in R^2, stiffness k=kt, dashpot c=ct>0. Set chi=2a/3, u=chi w3, e^2=1e-6 (m/s)^2, b=sqrt(|s|^2+u^2+e^2). Trial F0=-k x-c s. Cap C=mu N sqrt(|s|^2+e^2)/b. F=F0 min(1,C/|F0|) (zero if F0=0). M=-chi mu N u/b. Elastic rate z=-(F+k x)/c; remaining slip g=s-z. x'=w3(-x2,x1)+z. Tangential stored energy Ut=k |x|^2/2. Total E=m|v|^2/2+I|w|^2/2+U+Ut. Continuous powers: Dn=(N-f)(-vz), Dc=c|z|^2, Dg=-F dot g, Dw=-M w3. At release x is reset to zero; declare D_event=Ut(pre), with continuous v,w. This is an explicit assumed reset, not a derived physical dissipation law.

## D: prescribed-pressure distributed gross slip

Pressure on a disk: pc(r)=N(alpha+1)/(pi a^2) (1-r^2/a^2)^alpha, alpha>=0. For local position rho=(X,Y) relative to patch centre, u(rho)=s+w3(-Y,X). Traction t=-mu pc u/|u| (isolated zero-slip point treated by quadrature; whole-patch rest unsupported under nonzero friction load). F=integral t dA, M=integral (X ty-Y tx) dA, Dp=integral mu pc |u| dA=-F dot s-M w3. No Kelvin storage or dashpot; x=z=0, g=s. E=m|v|^2/2+I|w|^2/2+U; powers Dn and Dp. At release D_event=0. Pure spin limiting moment magnitude is mu N a (alpha+1) B(3/2,alpha+1). The integrator rejects modeled slip/spin reversals under friction rather than treating them as sticking.

## Numerical integration

Fixed-step classical RK4, release bracket refined by bisection of the step to the requested event-time bracket width. Export separate pre/post records at identical event time and a later free-flight record. Upper indentation bound checked on intermediate stages and accepted endpoints. Negative trial d is clipped for force evaluation to locate the release event. Stage checks are not a certified bound over all continuous time. HCEA integrates continuous balances using trapezoids on the exported grid, not the RK4 internal stages. See HCEA_METHODOLOGY.md.
