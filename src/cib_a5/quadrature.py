"""A4 research quadrature; normalized disk with prescribed power-law pressure."""
from functools import lru_cache
import numpy as np
from scipy.special import roots_jacobi, beta
from scipy.integrate import quad_vec

@lru_cache(maxsize=128)
def nodes(n,a,b):
    x,w=roots_jacobi(n,a,b)
    return x,w

def check(q,alpha,n):
    if not (np.isfinite(q) and q>=0 and np.isfinite(alpha) and alpha>=0 and isinstance(n,int) and n>=2):
        raise ValueError('finite q,alpha >= 0 and integer n>=2 required')

def shifted(q,alpha,n=64,eps=2e-11):
    """Return signed Fx,Fy,M,D; D evaluated directly, not from force/moment.
    q<0.5: center-based Jacobi radial/midpoint angular rule (smooth velocity).
    q>=0.5: polar coordinates about zero-slip point, half-domain symmetry.
    """
    check(q,alpha,n)
    if q==0: return np.array([-1.,0.,0.,1.])
    if q<.5:
        x,w=nodes(n,alpha,0.); t=(x+1)/2; w=w*(alpha+1)/2**(alpha+1)
        theta=2*np.pi*(np.arange(4*n)+.5)/(4*n)
        X=np.sqrt(t)[:,None]*np.cos(theta); Y=np.sqrt(t)[:,None]*np.sin(theta)
        ux=1-q*Y; uy=q*X; mod=np.hypot(ux,uy)
        fx=-ux/mod; fy=-uy/mod; moment=X*fy-Y*fx
        return np.array([np.sum(w*np.mean(z,axis=1)) for z in (fx,fy,moment,mod)])
    b=1/q; c=2*(alpha+1)/np.pi
    # Integrate scaled power to keep the angular integration uniformly conditioned.
    if q<1:
        u,w=nodes(n,alpha,alpha)
        def fun(theta):
            s=np.sin(theta); z=np.cos(theta)
            cp=np.sqrt((1-q)*(1+q)+q*q*z*z)
            rho=b*cp+z*u
            fac=c*z**(2*alpha+1)*q*z/cp
            j1=fac*np.dot(w,rho); j2=fac*np.dot(w,rho*rho)
            return np.array([-cp*j1,b*cp*j1-j2, q/(1+q)*j2])
        lim=np.pi/2; points=[]
    else:
        x,w=nodes(n,alpha,0.); u=(x+1)/2; w=w/2**(alpha+1)
        gap=(1-b)*(1+b)
        def fun(phi):
            cp=np.cos(phi); root=np.sqrt(gap+b*b*cp*cp)
            if cp>=0:
                L=root+b*cp; d=gap/L if L else 0.
            else:
                d=root-b*cp; L=gap/d if d else 0.
            if L==0: return np.zeros(3)
            rho=L*u
            fac=c*L**(alpha+1)*w*(rho+d)**alpha
            j1=np.dot(fac,rho); j2=np.dot(fac,rho*rho)
            return np.array([-cp*j1,b*cp*j1-j2,q/(1+q)*j2])
        lim=np.pi/2 if q==1 else np.pi; points=[np.pi/2] if q>1 else []
    val,err,info=quad_vec(fun,0,lim,epsabs=eps,epsrel=eps,points=points,full_output=True)
    if not info.success: raise RuntimeError(info.message)
    return np.array([val[0],0.,val[1],val[2]*(1+q)])

def pure_spin(alpha):
    check(0,alpha,2)
    return (alpha+1)*beta(1.5,alpha+1)
