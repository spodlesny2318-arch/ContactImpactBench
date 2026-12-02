"""Regenerate the nine A6.1 coherent client trajectories (requires g++ and Boost headers).
Run with installed candidate wheel. Write a new folder, never overwrite evidence.
"""
import subprocess, pathlib, sys
from cib_a5 import baseline,Initial
here=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=False)
cases=[('V1',baseline(law='B',pressure=39500,zeta=.22,m=.46,R=.10,I=.0031,mu=.39,cn=2100),Initial((3.9,-.8,-3.1),(.8,-1.5,-43))),('V2',baseline(law='A',pressure=68500,zeta=.37,m=.69,R=.13,I=.0075,mu=.47,cn=2900),Initial((4.4,1.4,-4.2),(-1.5,.7,78))),('V3',baseline(law='B',pressure=92000,zeta=.15,m=.86,R=.15,I=.012,mu=.30,cn=4100),Initial((5.7,-2.2,-5.1),(2.2,-.9,-26)))]
for name in ('client','client_half'):
 subprocess.run(['g++','-O2','-std=c++17',str(here/(name+'.cpp')),'-o',str(out/name)],check=True)
for name,p,ic in cases:
 for label,exe,closure in [('correct','client',1),('zero','client',2),('half','client_half',2)]:
  args=[p.m,p.R,p.I,p.pressure,p.mu,p.cn,p.kt,p.ct,int(p.law=='B'),closure,*ic.v,*ic.w,5e-6]
  subprocess.run([str(out/exe),str(out/f'{name}_{label}.csv'),*map(str,args)],check=True)
