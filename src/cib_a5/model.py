from dataclasses import dataclass, asdict
from math import isfinite, pi, sqrt
import numpy as np
@dataclass(frozen=True)
class Model:
    m: float
    R: float
    I: float
    pressure: float
    mu: float
    cn: float
    law: str='A'
    closure: str='kelvin'
    kt: float|None=None
    ct: float|None=None
    alpha: float=0.
    radial_nodes: int=64
    def __post_init__(self):
        nums=(self.m,self.R,self.I,self.pressure,self.mu,self.cn,self.alpha)
        if not all(isfinite(x) for x in nums) or min(nums[:4])<=0 or min(nums[4:])<0:raise ValueError('invalid physical parameters')
        if self.law not in ('A','B') or self.closure not in ('kelvin','distributed'):raise ValueError('unknown law or closure')
        if not isinstance(self.radial_nodes,int) or self.radial_nodes<16:raise ValueError('radial_nodes >=16 required')
        if self.closure=='kelvin':
            if self.kt is None or self.ct is None or not all(isfinite(x) and x>0 for x in (self.kt,self.ct)):raise ValueError('Kelvin requires kt,ct >0')
        elif self.kt is not None or self.ct is not None:raise ValueError('distributed closure excludes Kelvin storage and damping')
    def metadata(self):
        p=asdict(self);p['event_policy']='declared_reset' if self.closure=='kelvin' else 'zero_storage';return p
    @classmethod
    def from_metadata(cls,p):return cls(**{k:p[k] for k in cls.__dataclass_fields__ if k in p})
@dataclass(frozen=True)
class Initial:
    v: tuple=(4.,0.,-4.)
    w: tuple=(0.,0.,20.)
    def state(self):
        v=np.asarray(self.v,float); w=np.asarray(self.w,float)
        if v.shape!=(3,) or w.shape!=(3,) or not np.all(np.isfinite(v)) or not np.all(np.isfinite(w)) or v[2]>=0:raise ValueError('initial approach requires finite 3-vectors and vz<0')
        return np.r_[0.,v,w,0.,0.]
def baseline(law='A',pressure=55160.,zeta=.25,**overrides):
    p=dict(m=.62,R=.12,I=2*.62*.12**2/3,pressure=pressure,mu=.55,cn=3000.,law=law,closure='kelvin');p.update(overrides)
    if p['closure']=='kelvin':
        p.setdefault('kt',pi*(1+1.5**2)/(1.5**2-1)*p['pressure']*p['R']/2+8000)
        p.setdefault('ct',2*zeta*sqrt(p['kt']*p['m']*p['I']/(p['I']+p['m']*p['R']**2)))
    return Model(**p)
