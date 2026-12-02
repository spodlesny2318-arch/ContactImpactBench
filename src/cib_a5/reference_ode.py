"""Independent DOP853 implementation of distributed equations; no solver imports."""
import numpy as np
from scipy.special import beta
from scipy.integrate import solve_ivp
from .reference import reference

def integrate(p,initial,max_step=100e-6):
    def fun(t,y):
        d=max(y[0],0.);vx,vy,vz,wx,wy,wz=y[1:7]
        elastic=np.pi*p.pressure*d*(2*p.R if p.law=='A' else 2*p.R-d)
        normal=max(0.,elastic-p.cn*d*vz)
        a=np.sqrt(2*p.R*d);sx=vx-p.R*wy;sy=vy+p.R*wx;u=np.hypot(sx,sy)
        if normal==0 or p.mu==0:fx=fy=mz=0.
        elif u==0:
            if a*abs(wz)==0:raise ValueError('full-slip reference at rest')
            fx=fy=0.;mz=-np.sign(wz)*p.mu*normal*a*(p.alpha+1)*beta(1.5,p.alpha+1)
        else:
            fx0,_,mz0,_=reference(a*abs(wz)/u,p.alpha)
            fx=p.mu*normal*fx0*sx/u;fy=p.mu*normal*fx0*sy/u;mz=p.mu*normal*a*np.sign(wz)*mz0
        return [-vz,fx/p.m,fy/p.m,normal/p.m,p.R*fy/p.I,-p.R*fx/p.I,mz/p.I,0.,0.]
    def ev(t,y):return y[0]
    ev.direction=-1;ev.terminal=True
    sol=solve_ivp(fun,(0,.05),initial.state(),events=ev,method='DOP853',rtol=1e-10,atol=1e-12,max_step=max_step)
    if not sol.success or len(sol.t_events[0])!=1:raise RuntimeError('reference failed')
    return sol.t_events[0][0],sol.y_events[0][0]
