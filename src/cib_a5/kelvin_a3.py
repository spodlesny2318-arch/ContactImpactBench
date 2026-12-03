"""A3 fixed-step RK4, independent of A1/A2/CIB. SI, ct>0 only."""
from math import pi,sqrt,hypot,isfinite
import numpy as np
FIELDS='t mode event delta vx vy vz w1 w2 w3 x1 x2 z1 z2 g1 g2 N Fx Fy M D_event'.split()
def parameters(case):
    name,law,p,zeta,vx,vn,w3=case
    m,R=.62,.12; I=2*m*R**2/3; k=pi*(1+1.5**2)/(1.5**2-1)*p*R/2+8000
    return dict(case=name,law=law,pressure=p,zeta=zeta,m=m,R=R,I=I,mu=.55,cn=3000.,kt=k,ct=2*zeta*sqrt(k*m*I/(I+m*R*R)),event_policy='declared_reset'),np.array([0.,vx,0.,-vn,0.,0.,w3,0.,0.])
def solve(p,y0,h,event_tol=1e-12,max_time=.05):
    m,R,I,mu,P,cn,k,c=[p[n] for n in ('m','R','I','mu','pressure','cn','kt','ct')];law=p['law']
    if not all(isfinite(a) for a in [m,R,I,mu,P,cn,k,c,h,event_tol,*y0]) or min(m,R,I,P,k,c,h,event_tol)<=0 or min(mu,cn)<0 or law not in ('A','B') or h>1e-3 or y0[0]!=0 or y0[3]>=0:raise ValueError('outside solver scope')
    def guard(y):
        if not np.all(np.isfinite(y)):raise ValueError('nonfinite RK4 state')
        # Negative trial indentation is allowed only for locating release;
        # the upper geometry bound applies even to intermediate stages.
        if y[0]>R:raise ValueError('indentation exceeds reduced geometry range')
    def primitive(y):
        guard(y)
        d,vx,vy,vz,w1,w2,w3,x1,x2=y; d=max(0.,d)
        sx,sy=vx-R*w2,vy+R*w1;chi=2/3*sqrt(2*R*d)
        fel=2*pi*R*P*d if law=='A' else pi*P*(2*R*d-d*d)
        N=max(0.,fel-cn*d*vz);u=chi*w3;den=sqrt(sx*sx+sy*sy+u*u+1e-6)
        rad=mu*N;cap=rad*sqrt(sx*sx+sy*sy+1e-6)/den
        Fx,Fy=-k*x1-c*sx,-k*x2-c*sy;fn=hypot(Fx,Fy)
        if fn>cap:Fx*=cap/fn;Fy*=cap/fn
        z1,z2=-(Fx+k*x1)/c,-(Fy+k*x2)/c
        return N,Fx,Fy,-chi*rad*u/den,z1,z2,sx-z1,sy-z2
    def rhs(y):
        N,Fx,Fy,M,z1,z2,_,_=primitive(y)
        return np.array([-y[3],Fx/m,Fy/m,N/m,R*Fy/I,-R*Fx/I,M/I,-y[6]*y[8]+z1,y[6]*y[7]+z2])
    def advance(y,dt):
        a=rhs(y);b=rhs(y+dt*a/2);c1=rhs(y+dt*b/2);d=rhs(y+dt*c1)
        z=y+dt*(a+2*b+2*c1+d)/6;guard(z);return z
    def row(t,y,event=''):
        N,Fx,Fy,M,z1,z2,g1,g2=primitive(y)
        if y[0]>1e-10 and (N<=0 or y[0]>R):raise ValueError('early force loss or indentation outside scope')
        return dict(zip(FIELDS,[float(t),'contact',event,*map(float,y),z1,z2,g1,g2,N,Fx,Fy,M,0.]))
    y=np.array(y0,dtype=float);rows=[row(0,y)];t=0.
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
            pre=row(t+tau,ye,'pre');rows.append(pre)
            post=pre.copy();post.update(mode='free',event='post',x1=0.,x2=0.,z1=0.,z2=0.,g1=0.,g2=0.,N=0.,Fx=0.,Fy=0.,M=0.,D_event=float(.5*k*(ye[7:9]@ye[7:9])))
            rows.append(post);free=post.copy();free.update(t=post['t']+h,event='',D_event=0.);rows.append(free)
            return rows,dict(bracket_s=hi-lo,guard_m=event_guard,grid_end_s=t+h,steps=i)
        if not np.all(np.isfinite(yn)) or yn[0]<=0:raise ValueError('invalid trajectory')
        y=yn;t=i*h;rows.append(row(t,y))
    raise ValueError('no release within max_time')
