"""Distributed audit independent of the solver quadrature; Includes the A6 constitutive supplement."""
import numpy as np
from scipy.special import beta
from .kelvin_checks import check_kelvin_equality
from .model import Model
from .hcea import audit as kelvin_audit,TOL
from .reference import reference
from .solver import FIELDS

def audit(rows,p,full=False):
    if isinstance(p,Model):p=p.metadata()
    model=Model.from_metadata(p)
    if 'event_policy' in p and p['event_policy'] != model.metadata()['event_policy']:
        raise ValueError('event_policy inconsistent with closure')
    # Validate the complete public trace schema before dispatching to either closure.
    nums=[k for k in FIELDS if k not in ('mode','event')]
    try:
        rows=[{**r,**{k:float(r[k]) for k in nums}} for r in rows]
        if len(rows)<4 or not all(r['mode'] in ('contact','free') and r['event'] in ('','pre','post') and all(np.isfinite(r[k]) for k in nums) for r in rows):
            raise ValueError('invalid trace values')
    except (KeyError,TypeError,OverflowError) as e:
        raise ValueError('invalid trace schema') from e
    if any(r['delta'] < -TOL['geometry_m'] or r['delta']>model.R for r in rows):
        raise ValueError('indentation outside declared model range')
    if model.closure=='kelvin':
        if any(r['D_patch']!=0. for r in rows):raise ValueError('D_patch must be zero for Kelvin closure')
        if np.hypot(rows[0]['x1'],rows[0]['x2'])>TOL['geometry_m']:
            raise ValueError('initial Kelvin memory must be zero')
        return check_kelvin_equality(rows,model,kelvin_audit(rows,model.metadata()))
    T=TOL;m,R,I,P,mu,cn,alpha=(model.m,model.R,model.I,model.pressure,model.mu,model.cn,model.alpha)
    nums='t delta vx vy vz w1 w2 w3 x1 x2 z1 z2 g1 g2 N Fx Fy M D_event D_patch'.split();n=len(rows)
    a={k:np.array([float(r[k]) for r in rows]) for k in nums}
    if n<4 or not all(np.all(np.isfinite(v)) for v in a.values()):raise ValueError('invalid trace')
    t=a['t'];d=a['delta'];v=np.column_stack([a[k] for k in ('vx','vy','vz')]);w=np.column_stack([a[k] for k in ('w1','w2','w3')]);F=np.column_stack([a['Fx'],a['Fy'],a['N']]);M=a['M'];tau=np.column_stack([R*a['Fy'],-R*a['Fx'],M]);s=v[:,:2]+R*np.column_stack([-w[:,1],w[:,0]])
    dt=np.diff(t);idx=np.where(dt==0)[0];flags=[]
    if len(idx)!=1 or np.any(dt<0) or v[0,2]>=0 or abs(d[0])>T['geometry_m']:raise ValueError('expected complete single impact')
    j=int(idx[0]);contact=np.arange(n)<=j
    if j<1 or j>n-3 or [r['mode'] for r in rows]!=['contact']*(j+1)+['free']*(n-j-1) or [r['event'] for r in rows]!=['']*j+['pre','post']+['']*(n-j-2):raise ValueError('invalid event ordering')
    def check(code,vals,limit):
        vals=np.asarray(vals);i=int(np.argmax(np.abs(vals)));val=float(vals.flat[i]);
        if abs(val)>limit:flags.append(dict(code=code,index=i,value=val,limit=limit))
    def norm(x):return np.linalg.norm(x,axis=1)
    if np.any(d< -T['geometry_m']) or np.any(d>R):raise ValueError('geometry outside scope')
    f=2*np.pi*R*P*d if model.law=='A' else np.pi*P*(2*R*d-d*d)
    U=np.pi*R*P*d*d if model.law=='A' else np.pi*P*(R*d*d-d**3/3)
    K=.5*m*np.sum(v*v,axis=1)+.5*I*np.sum(w*w,axis=1);E=K+U
    check('normal_law',a['N']-np.where(contact,np.maximum(0,f-cn*d*v[:,2]),0.),T['force_N'])
    check('free_geometry',d[~contact],T['geometry_m']);check('free_force',norm(F[~contact]),T['force_N']);check('free_moment',M[~contact],T['moment_Nm'])
    for k in ('x1','x2','z1','z2'):check('forbidden_memory_'+k,a[k],T['kin_m'] if k.startswith('x') else T['rate_m_s'])
    check('slip_export',norm(np.column_stack([a['g1'],a['g2']])-np.where(contact[:,None],s,0.)),T['rate_m_s'])
    check('forbidden_event_budget',a['D_event'],T['event_J']);check('event_geometry',d[j:j+2],T['geometry_m']);check('event_force',norm(F[j:j+2]),T['force_N']);check('event_moment',M[j:j+2],T['moment_Nm'])
    check('velocity_jump',v[j+1]-v[j],T['jump_v']);check('angular_velocity_jump',w[j+1]-w[j],T['jump_w'])
    if np.any(v[j:j+2,2]<=0):flags.append(dict(code='event_not_unloading',index=j,value=float(v[j,2]),limit=0.))
    Dn=np.where(contact,(a['N']-f)*(-v[:,2]),0.);Dp=-np.sum(F[:,:2]*s,axis=1)-M*w[:,2]
    check('negative_normal_dissipation',np.minimum(Dn,0),T['power_W']);check('negative_patch_dissipation',np.minimum(Dp,0),T['power_W']);check('patch_power_identity',a['D_patch']-Dp,1e-6)
    radius=np.sqrt(2*R*np.maximum(d,0));speed=norm(s);q=np.divide(radius*abs(w[:,2]),speed,out=np.full(n,np.inf),where=speed>0)
    check('force_bound',np.maximum(norm(F[:,:2])-mu*a['N'],0),T['force_N']);check('moment_bound',np.maximum(abs(M)-mu*a['N']*radius,0),T['moment_Nm'])
    ids=np.arange(j+1) if full else np.unique(np.r_[np.linspace(0,j,33).round().astype(int),np.argmin(abs(q[:j+1]-1))]);maxfe=maxme=maxde=0.
    for i in ids:
        N=max(0.,f[i]-cn*d[i]*v[i,2]);a0=radius[i];sp=speed[i];spin=w[i,2]
        if N==0 or mu==0:fr=np.zeros(2);mr=dr=0.
        elif sp==0:
            if spin*a0==0:raise ValueError('undefined full-slip state')
            fr=np.zeros(2);mr=-np.sign(spin)*mu*N*a0*(alpha+1)*beta(1.5,alpha+1);dr=-mr*spin
        else:
            u,_,b,c=reference(q[i],alpha);fr=mu*N*u*s[i]/sp;mr=mu*N*a0*b*np.sign(spin);dr=mu*N*sp*c
        maxfe=max(maxfe,float(np.linalg.norm(F[i,:2]-fr)));maxme=max(maxme,abs(M[i]-mr));maxde=max(maxde,abs(a['D_patch'][i]-dr))
    check('distributed_force_reference',maxfe,T['force_N']);check('distributed_moment_reference',maxme,T['moment_Nm']);check('distributed_power_reference',maxde,1e-6)
    def integ(x):return dt*(x[:-1]+x[1:])/2
    def ivec(x):return dt[:,None]*(x[:-1]+x[1:])/2
    cont=dt>0;re=np.diff(E)+integ(Dn+Dp);er=float(E[j+1]-E[j]+a['D_event'][j+1]);re[j]=er
    check('local_energy',re[cont],T['local_J']);check('event_energy',er,T['event_J']);check('global_energy',sum(re),T['global_J']);check('absolute_energy',sum(abs(re)),T['absolute_J'])
    check('kinetic_work',(np.diff(K)-integ(np.sum(F*v,axis=1)+np.sum(tau*w,axis=1)))[cont],T['local_J']);check('storage_work',(np.diff(U)-integ(np.where(contact,-f*v[:,2],0.)))[cont],T['local_J'])
    check('linear_momentum',norm((m*np.diff(v,axis=0)-ivec(F))[cont]),T['momentum_Ns']);check('angular_momentum',norm((I*np.diff(w,axis=0)-ivec(tau))[cont]),T['angular_Nms']);check('normal_kinematics',(np.diff(d)+integ(np.where(contact,v[:,2],0.)))[cont],T['normal_m'])
    return dict(status='FAIL' if flags else ('PASS_ALL_RECORDS' if full else 'PASS_SAMPLED_CONSTITUTIVE'),rows=n,constitutive_rows=len(ids),contact_rows=j+1,global_residual_J=float(sum(re)),absolute_residual_J=float(sum(abs(re))),max_local_J=float(max(abs(re[cont]))),max_event_J=abs(er),normal_dissipation_J=float(sum(integ(Dn))),patch_dissipation_J=float(sum(integ(Dp))),max_force_ref_N=maxfe,max_moment_ref_Nm=maxme,max_power_ref_W=maxde,flag_codes=sorted(set(f['code'] for f in flags)),flags=flags)
