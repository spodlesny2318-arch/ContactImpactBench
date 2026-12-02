"""HCEA A2 research prototype. Independent of ContactImpactBench and any solver.
SI units. Fixed planar contact, spherical rigid body, constant tangential k,c.
CSV rows: one-sided pre/post samples at equal event time; no quadrature across jump.
"""
import argparse, csv, json, math
from pathlib import Path
import numpy as np

FIELDS='t mode event delta vx vy vz w1 w2 w3 x1 x2 z1 z2 g1 g2 N Fx Fy M D_event'.split()
# Demonstration budgets, fixed before running the fixture matrix, not calibrated.
TOL=dict(local_J=1e-5,absolute_J=1e-4,global_J=1e-4,event_J=1e-8,
         kin_m=1e-7,normal_m=1e-7,momentum_Ns=1e-5,angular_Nms=1e-6,
         force_N=1e-6,moment_Nm=1e-7,rate_m_s=1e-8,power_W=1e-7,
         jump_v=1e-9,jump_w=1e-9,geometry_m=1e-10)
NUM=[f for f in FIELDS if f not in ('mode','event')]

def read(path):
    with open(path,newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        if not set(FIELDS)<=set(reader.fieldnames or []):
            raise ValueError('missing required columns: '+str(sorted(set(FIELDS)-set(reader.fieldnames or []))))
        return [{**{k:float(r[k]) for k in NUM},'mode':r['mode'],'event':r['event']} for r in reader]

def audit(rows,p,tol=None):
    T={**TOL,**(tol or {})}
    if any(not math.isfinite(v) or v<=0 for v in T.values()): raise ValueError('invalid tolerance')
    m,R,I,mu,pressure,cn,k,c=[float(p[f]) for f in ('m','R','I','mu','pressure','cn','kt','ct')]
    if not all(math.isfinite(v) for v in (m,R,I,mu,pressure,cn,k,c)) or min(m,R,I,pressure,k)<=0 or min(mu,cn,c)<0 or p['law'] not in ('A','B') or p['event_policy'] not in ('zero_storage','declared_reset'):
        raise ValueError('invalid parameters or event policy')
    if len(rows)<3: raise ValueError('at least three rows required')
    if any(r['mode'] not in ('contact','free') or r['event'] not in ('','pre','post') or not all(math.isfinite(r[f]) for f in NUM) for r in rows): raise ValueError('invalid row values')
    # This prototype requires one entire impact starting at touch and ending after lift-off.
    if rows[0]['mode']!='contact' or rows[-1]['mode']!='free' or rows[0]['event'] or rows[-1]['event'] or rows[0]['vz']>=0 or abs(rows[0]['delta'])>T['geometry_m']:
        raise ValueError('expected complete single impact from touch to free flight')
    flags=[]; intervals=[]; events=[]; Ds=np.zeros(4); rs=[]; event_rs=[]
    def check(code,val,lim,i):
        if abs(val)>lim: flags.append(dict(code=code,row=i,t=rows[i]['t'],value=float(val),limit=lim))
    def vec(r,*names):return np.array([r[n] for n in names])
    def state(r,i):
        d=r['delta']; v=vec(r,'vx','vy','vz'); w=vec(r,'w1','w2','w3'); x=vec(r,'x1','x2'); z=vec(r,'z1','z2'); g=vec(r,'g1','g2'); F=vec(r,'Fx','Fy'); N=r['N']; M=r['M']; s=v[:2]+R*np.array([-w[1],w[0]])
        if d < -T['geometry_m'] or (p['law']=='B' and d>R): raise ValueError('indentation outside declared model range')
        f=2*np.pi*R*pressure*d if p['law']=='A' else np.pi*pressure*(2*R*d-d*d)
        U=np.pi*R*pressure*d*d if p['law']=='A' else np.pi*pressure*(R*d*d-d**3/3)
        K=.5*m*(v@v)+.5*I*(w@w); Ut=.5*k*(x@x)
        D=np.zeros(4); xd=np.zeros(2)
        if r['mode']=='contact':
            check('normal_law',N-max(0.,f-cn*d*v[2]),T['force_N'],i)
            check('kelvin_law',np.linalg.norm(F+k*x+c*z),T['force_N'],i)
            check('slip_split',np.linalg.norm(s-z-g),T['rate_m_s'],i)
            chi=2/3*np.sqrt(max(0.,2*R*d))
            if chi>1e-12: check('friction_bound',max(0.,np.hypot(np.linalg.norm(F),M/chi)-mu*max(N,0)),T['force_N'],i)
            else:
                check('zero_area_moment',M,T['moment_Nm'],i)
                check('zero_area_force',np.linalg.norm(F),T['force_N'],i)
            D=np.array([(N-f)*(-v[2]),c*(z@z),-F@g,-M*w[2]])
            for j,name in enumerate(('normal','viscous','plastic','spin')):check('negative_'+name+'_dissipation',min(0.,D[j]),T['power_W'],i)
            xd=w[2]*np.array([-x[1],x[0]])+z
        else:
            check('free_delta',d,T['geometry_m'],i); check('free_xi',np.linalg.norm(x),T['geometry_m'],i)
            check('free_rate',np.linalg.norm(np.r_[z,g]),T['rate_m_s'],i)
            check('free_force',np.linalg.norm(np.r_[F,N]),T['force_N'],i);check('free_moment',M,T['moment_Nm'],i)
        if r['event']!='post':check('misplaced_event_budget',r['D_event'],T['event_J'],i)
        force=np.r_[F,N]; torque=np.array([R*F[1],-R*F[0],M]); power=force@v+torque@w
        return dict(E=K+U+Ut,K=K,U=U,Ut=Ut,D=D,xd=xd,v=v,w=w,x=x,force=force,torque=torque,power=power,stored_rate=f*(-v[2])+k*x@xd if r['mode']=='contact' else 0.)
    S=[state(r,i) for i,r in enumerate(rows)]
    for i in range(1,len(rows)):
        a,b=rows[i-1],rows[i]; A,B=S[i-1],S[i]; h=b['t']-a['t']; de=B['E']-A['E']
        if h==0:
            if (a['mode'],b['mode'],a['event'],b['event'])!=('contact','free','pre','post'):raise ValueError('invalid equal-time event pair')
            for r in (a,b):check('event_geometry',r['delta'],T['geometry_m'],i)
            if a['vz']<=0 or b['vz']<=0:flags.append(dict(code='event_not_unloading',row=i,t=b['t'],value=b['vz'],limit=0))
            check('velocity_jump',np.linalg.norm(B['v']-A['v']),T['jump_v'],i);check('angular_velocity_jump',np.linalg.norm(B['w']-A['w']),T['jump_w'],i)
            check('event_contact_force',np.linalg.norm(A['force']),T['force_N'],i);check('event_contact_torque',np.linalg.norm(A['torque']),T['moment_Nm'],i)
            budget=b['D_event']; expected=A['Ut']
            check('negative_event_budget',min(0.,budget),T['event_J'],i)
            if p['event_policy']=='zero_storage':check('nonzero_release_storage',expected,T['event_J'],i);check('forbidden_event_budget',budget,T['event_J'],i)
            else:check('event_budget_vs_storage',budget-expected,T['event_J'],i)
            re=de+budget;check('event_energy',re,T['event_J'],i);event_rs.append(re)
            events.append(dict(row=i,t=b['t'],E_pre_J=A['E'],E_post_J=B['E'],stored_pre_J=expected,declared_J=budget,residual_J=re))
            continue
        if h<0 or a['mode']!=b['mode'] or a['event']=='pre' or b['event']=='post':raise ValueError('missing, unordered or unpaired event samples')
        D=.5*h*(A['D']+B['D']);Ds+=D; re=de+D.sum();rs.append(re)
        rk=B['K']-A['K']-.5*h*(A['power']+B['power']);ru=B['U']+B['Ut']-A['U']-A['Ut']-.5*h*(A['stored_rate']+B['stored_rate'])
        check('local_energy',re,T['local_J'],i);check('kinetic_work',rk,T['local_J'],i);check('storage_work',ru,T['local_J'],i)
        check('linear_momentum',np.linalg.norm(m*(B['v']-A['v'])-.5*h*(A['force']+B['force'])),T['momentum_Ns'],i)
        check('angular_momentum',np.linalg.norm(I*(B['w']-A['w'])-.5*h*(A['torque']+B['torque'])),T['angular_Nms'],i)
        kerr=np.linalg.norm(B['x']-A['x']-.5*h*(A['xd']+B['xd']));check('xi_kinematics',kerr,T['kin_m'],i)
        if a['mode']=='contact':check('normal_kinematics',b['delta']-a['delta']+.5*h*(A['v'][2]+B['v'][2]),T['normal_m'],i)
        intervals.append(dict(row=i,t=b['t'],h=h,energy_residual_J=re,kinetic_work_residual_J=rk,storage_work_residual_J=ru,xi_defect_m=kerr))
    if len(events)!=1:raise ValueError('expected exactly one complete lift-off event')
    glob=sum(rs)+sum(event_rs); absum=sum(map(abs,rs))+sum(map(abs,event_rs));check('global_energy',glob,T['global_J'],len(rows)-1);check('absolute_energy',absum,T['absolute_J'],len(rows)-1)
    status='FAIL' if flags else ('PASS_DECLARED_RESET' if events[0]['stored_pre_J']>T['event_J'] else 'PASS')
    return dict(status=status,rows=len(rows),global_residual_J=glob,absolute_residual_J=absum,max_local_J=max(map(abs,rs),default=0),max_event_J=max(map(abs,event_rs),default=0),initial_energy_J=S[0]['E'],final_energy_J=S[-1]['E'],dissipation_J=dict(zip(('normal','viscous','plastic','spin'),map(float,Ds))),events=events,flag_codes=sorted(set(f['code'] for f in flags)),flags=flags,intervals=intervals,tolerances=T)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('trace');ap.add_argument('metadata');ap.add_argument('--out',default='audit_report.json');ap.add_argument('--intervals');a=ap.parse_args()
    try:
        report=audit(read(a.trace),json.loads(Path(a.metadata).read_text()))
        intervals=report.pop('intervals')
        if a.intervals:
            with open(a.intervals,'w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(intervals[0]));w.writeheader();w.writerows(intervals)
    except (ValueError,KeyError,TypeError,OSError) as e: report={'status':'INVALID_INPUT','reason':str(e)}
    Path(a.out).write_text(json.dumps(report,indent=2,allow_nan=False));print(report['status'],report.get('flag_codes',report.get('reason','')))
    return 0 if report['status'].startswith('PASS') else 1
if __name__=='__main__':raise SystemExit(main())
