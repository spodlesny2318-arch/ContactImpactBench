"""Run installed-wheel tests outside checkout; retain logs and historical regression output."""
import json, pathlib, shutil, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parent
LOG=ROOT/'verification-ci'; LOG.mkdir(exist_ok=True)
wheels=list((ROOT/'dist').glob('*.whl'))
if len(wheels)!=1: raise SystemExit('Expected exactly one wheel in dist')
def run(name,args,cwd=None,expected=0):
    print(name,flush=True)
    p=subprocess.run([sys.executable,*args],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    (LOG/(name+'.log')).write_text(p.stdout,encoding='utf-8');print(p.stdout,flush=True)
    if p.returncode!=expected: raise SystemExit(f'{name}: expected {expected}, got {p.returncode}')
run('install',['-m','pip','install',*(['--no-deps'] if '--no-deps' in sys.argv else []),'--force-reinstall',str(wheels[0])])
with tempfile.TemporaryDirectory(prefix='cib_installed_') as tmp:
    t=pathlib.Path(tmp)
    for n in ('tests','examples','results','evidence','provenance'): shutil.copytree(ROOT/n,t/n)
    # The historical provenance test hashes archived source files as well as the standalone reference.
    shutil.copytree(ROOT/'src',t/'src')
    run('environment',['-c','import contactimpactbench,cib_a5,sys,numpy,scipy; print(sys.version,numpy.__version__,scipy.__version__,contactimpactbench.__file__,cib_a5.__file__); assert contactimpactbench.__version__==cib_a5.__version__=="0.2.0rc1"'],t)
    run('dependency_check',['-m','pip','check'],t)
    run('tests',['-m','pytest','-q','tests'],t)
    run('legacy_full',['-m','contactimpactbench','verify','--full','--output',str(LOG/'legacy_full.json')],t)
    run('kelvin',['-m','cib_a5','audit','results/kelvin.csv','results/kelvin.json','--out',str(LOG/'K.json')],t)
    run('simulate',['-m','cib_a5','simulate','examples/hybrid/slide.json','--step-us','20','--out','fresh'],t)
    run('distributed',['-m','cib_a5','audit','fresh.csv','fresh.json','--full','--out',str(LOG/'D.json')],t)
    c='from cib_a5 import baseline; import json; print(json.dumps(baseline(law="B",pressure=39500,zeta=.22,m=.46,R=.10,I=.0031,mu=.39,cn=2100).metadata()))'
    (t/'V1.json').write_text(subprocess.check_output([sys.executable,'-c',c],cwd=t,text=True),encoding='utf-8')
    run('fault',['-m','cib_a5','audit','evidence/V1_zero.csv','V1.json','--out',str(LOG/'fault.json')],t,1)
    assert 'K_spin_equality' in json.loads((LOG/'fault.json').read_text())['flag_codes']
    run('invalid',['-m','cib_a5','audit','missing.csv','V1.json'],t,2)
print('A7 installed-wheel verification PASS')
