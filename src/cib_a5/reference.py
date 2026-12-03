"""Independent reference: angular integration in original disk via complete elliptic integrals."""
import warnings
import numpy as np
from scipy.special import ellipe, ellipkm1
from scipy.integrate import quad, IntegrationWarning

def angular(w):
    if w==0: return 1.,0.,1.
    if w<1e-3:
        A=1+w*w/4+w**4/64+w**6/256
        Ap=w/2+w**3/16+3*w**5/128
        return A-w*Ap,Ap,A
    p=((1-w)/(1+w))**2
    E=ellipe(1-p)
    if p==0: return 2/np.pi,2/np.pi,4/np.pi
    K=ellipkm1(p)
    A=2*(1+w)*E/np.pi
    Ap=((1+w)*E+(w-1)*K)/(np.pi*w)
    F=((1+w)*E+(1-w)*K)/np.pi
    return F,Ap,A

class ReferenceConvergenceError(RuntimeError):
    """The independent reference failed its numerical consistency checks."""


def reference(q,alpha,eps=2e-12):
    if not all(np.isfinite(x) for x in (q,alpha,eps)) or q<0 or alpha<0 or eps<=0:
        raise ValueError('finite nonnegative q and alpha and positive eps required')
    if q==0:return np.array([-1.,0.,0.,1.])
    cuts=[0.,1/q,1.] if q>1 else [0.,1.]
    def component(r,j):
        F,Ap,A=angular(q*r)
        weight=2*(alpha+1)*r*((1-r)*(1+r))**alpha
        return weight*[-F,-r*Ap,A/(1+q)][j]
    def attempt(points):
        vals=[]; errs=[]
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always',IntegrationWarning)
            for j in range(3):
                parts=[quad(component,a,b,args=(j,),epsabs=eps/len(points),epsrel=eps,limit=300)
                       for a,b in zip(points,points[1:])]
                vals.append(sum(x[0] for x in parts));errs.append(sum(x[1] for x in parts))
        # Check independent force, torque and scaled-power integrations.
        budget= max(20*eps, 100*np.finfo(float).eps)
        residual=vals[2]+vals[0]/(1+q)+vals[1]*(q/(1+q))
        ok=(not any(issubclass(w.category,IntegrationWarning) for w in caught)
            and np.all(np.isfinite(vals+errs)) and max(errs)<=budget
            and abs(residual)<=budget)
        return ok,np.array([vals[0],0.,vals[1],vals[2]*(1+q)])
    ok,result=attempt(cuts)
    if not ok:
        # Resolve the endpoint/interior transition with a geometrically refined
        # radial partition. Still original-disk elliptic integration, not the solver.
        pivot=min(1.,1/q)
        extra=[pivot+sign*10.**(-k) for sign in (-1,1) for k in range(1,15)]
        points=sorted(set(cuts+[x for x in extra if 0<x<1]))
        ok,result=attempt(points)
    if not ok or not np.all(np.isfinite(result)):
        raise ReferenceConvergenceError('independent friction reference did not meet convergence checks')
    return result
