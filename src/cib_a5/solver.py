"""A5 full-slip branch; A3 Kelvin branch kept as separate closure."""
from math import pi,sqrt,isfinite
import numpy as np
from .model import Model,Initial
from . import kelvin_a3,quadrature
FIELDS=kelvin_a3.FIELDS+['D_patch']

def patch(s,w,a,N,mu,alpha,n=64,method=None):
    """Signed lab-frame friction force, axial moment and positive dissipation.
    No regularization at whole-patch rest under load."""
    s=np.asarray(s,float); speed=float(np.linalg.norm(s)); spin=abs(w)*a
    if N<=0 or mu==0:return np.zeros(2),0.,0.
    if speed==0:
        if spin==0:raise ValueError('whole-patch rest under load: full-slip law undefined')
        M=-np.sign(w)*mu*N*a*quadrature.pure_spin(alpha)
        return np.zeros(2),float(M),float(-M*w)
    q=spin/speed
    f,_,m,D=(method(q,alpha) if method is not None else quadrature.shifted(q,alpha,n))
    return mu*N*f*s/speed,float(np.sign(w)*mu*N*a*m),float(mu*N*speed*D)

def primitives(p,y,method=None):
    d=max(0.,float(y[0])); v=y[1:4]; w=y[4:7]; s=v[:2]+p.R*np.array([-w[1],w[0]])
    if d>p.R:raise ValueError('indentation exceeds reduced geometry range')
    f=2*pi*p.R*p.pressure*d if p.law=='A' else pi*p.pressure*(2*p.R*d-d*d)
    N=max(0.,f-p.cn*d*v[2]);a=sqrt(2*p.R*d)
    if d>1e-10 and N<=0:raise ValueError('early force loss outside scope')
    if N>0 and p.mu>0 and np.linalg.norm(s)+a*abs(w[2])<1e-8:raise ValueError('near whole-patch rest; stick transition outside scope')
    F,M,D=patch(s,w[2],a,N,p.mu,p.alpha,p.radial_nodes,method)
    return N,F,M,D,s

def rhs(p,y,method=None):
    N,F,M,D,s=primitives(p,y,method)
    return np.array([-y[3],* (F/p.m),N/p.m,p.R*F[1]/p.I,-p.R*F[0]/p.I,M/p.I,0.,0.])

def export(p,t,y,event='',method=None):
    N,F,M,D,s=primitives(p,y,method)
    return dict(zip(FIELDS,[float(t),'contact',event,*map(float,y),0.,0.,*map(float,s),float(N),*map(float,F),float(M),0.,float(D)]))

def tail(rows,h):
    post=rows[-1].copy();post.update(mode='free',event='post',x1=0.,x2=0.,z1=0.,z2=0.,g1=0.,g2=0.,N=0.,Fx=0.,Fy=0.,M=0.,D_event=0.,D_patch=0.)
    rows.append(post);free=post.copy();free.update(t=post['t']+h,event='');rows.append(free)

def solve(p:Model,initial:Initial,h=5e-6,max_time=.05,event_tol=1e-12):
    y=initial.state();p.metadata()
    if not all(isfinite(a) and a>0 for a in (h,max_time,event_tol)) or h>1e-3 or h>=max_time or event_tol>=h:raise ValueError('invalid time settings')
    if p.closure=='kelvin':
        r,info=kelvin_a3.solve(p.metadata(),y,h,event_tol,max_time=max_time)
        for z in r:z['D_patch']=0.
        return r,info
    # For dissipative full slip the slip direction and axial spin sign cannot reverse.
    # Reject stage crossings instead of silently integrating through a stick event.
    slip0=y[1:3]+p.R*np.array([-y[5],y[4]]); spin0=y[6]
    def guard(z):
        if not np.all(np.isfinite(z)):raise ValueError('nonfinite RK4 state')
        if z[0]>p.R:raise ValueError('indentation exceeds reduced geometry range')
        if p.mu>0 and z[0]>0:
            slip=z[1:3]+p.R*np.array([-z[5],z[4]])
            if (np.linalg.norm(slip0)>0 and slip@slip0<=0) or (spin0!=0 and z[6]*spin0<=0):
                raise ValueError('stage crosses zero slip/spin; refine step or use a stick model')
    def advance(y,h):
        guard(y);a=rhs(p,y);z=y+h*a/2;guard(z);b=rhs(p,z);z=y+h*b/2;guard(z);c=rhs(p,z);z=y+h*c;guard(z);d=rhs(p,z)
        z=y+h*(a+2*b+2*c+d)/6;guard(z);return z
    rows=[export(p,0.,y)];t=0.
    for i in range(1,int(max_time/h)+1):
        yn=advance(y,h)
        if yn[0]<=0 and yn[3]>0:
            if y[0]<=0:raise ValueError('step too large to resolve contact')
            lo,hi=0.,h
            while hi-lo>event_tol:
                mid=(lo+hi)/2
                if advance(y,mid)[0]>0:lo=mid
                else:hi=mid
            tau=(lo+hi)/2;ye=advance(y,tau);event_guard=float(ye[0]);ye[0]=0.
            rows.append(export(p,t+tau,ye,'pre'));tail(rows,h)
            return rows,dict(bracket_s=hi-lo,guard_m=event_guard,steps=i)
        if not np.all(np.isfinite(yn)) or yn[0]<=0:raise ValueError('invalid trajectory')
        t=i*h;y=yn;rows.append(export(p,t,y))
    raise ValueError('no release within max_time')
