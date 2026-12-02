"""Independent constitutive equality, without calls to the solver."""
import math
import numpy as np
from .hcea import TOL

def check_kelvin_equality(rows, p, base):
    if p.closure!='kelvin': raise ValueError('requires A5 Kelvin closure')
    force=[]; torque=[]
    for r in rows:
        if r['mode']!='contact': continue
        delta=max(0.,r['delta']);chi=(2/3)*math.sqrt(2*p.R*delta)
        sx=r['vx']-p.R*r['w2'];sy=r['vy']+p.R*r['w1'];w=r['w3']
        el=math.pi*p.pressure*delta*(2*p.R if p.law=='A' else 2*p.R-delta)
        N=max(0.,el-p.cn*delta*r['vz'])
        slip2=sx*sx+sy*sy+1e-6 # fixed regularization of A5 K law, SI (m/s)^2
        den=math.sqrt(slip2+(chi*w)**2)
        trial=np.array([-p.kt*r['x1']-p.ct*sx,-p.kt*r['x2']-p.ct*sy]);cap=p.mu*N*math.sqrt(slip2)/den
        norm=np.linalg.norm(trial)
        expected=trial*min(1.,cap/norm) if norm else trial
        moment=-p.mu*N*chi*chi*w/den
        force.append(float(np.linalg.norm(expected-np.array([r['Fx'],r['Fy']]))))
        torque.append(abs(moment-r['M']))
    f=max(force);m=max(torque);flags=[]
    if f>TOL['force_N']:flags.append('K_force_equality')
    if m>TOL['moment_Nm']:flags.append('K_spin_equality')
    if flags: base['status']='FAIL'
    for code,value,limit in [('K_force_equality',f,TOL['force_N']),('K_spin_equality',m,TOL['moment_Nm'])]:
        if code in flags: base['flags'].append(dict(code=code,value=value,limit=limit))
    base['flag_codes']=sorted(set(base['flag_codes']+flags))
    base.update(max_force_ref_N=f,max_moment_ref_Nm=m,constitutive_rows=len(force))
    return base
