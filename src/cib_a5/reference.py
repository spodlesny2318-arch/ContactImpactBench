"""Independent reference: angular integration in original disk via complete elliptic integrals."""
import numpy as np
from scipy.special import ellipe, ellipkm1
from scipy.integrate import quad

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

def reference(q,alpha,eps=2e-12):
    if q==0:return np.array([-1.,0.,0.,1.])
    cuts=[0.,1/q,1.] if q>1 else [0.,1.]
    def component(r,j):
        F,Ap,A=angular(q*r)
        weight=2*(alpha+1)*r*((1-r)*(1+r))**alpha
        return weight*[-F,-r*Ap,A/(1+q)][j]
    vals=[]
    for j in range(3):
        vals.append(sum(quad(component,a,b,args=(j,),epsabs=eps,epsrel=eps,limit=300)[0] for a,b in zip(cuts,cuts[1:])))
    return np.array([vals[0],0.,vals[1],vals[2]*(1+q)])
