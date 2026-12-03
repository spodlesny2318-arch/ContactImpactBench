"""A8.2 regression tests. Frozen records are not altered."""
from pathlib import Path
import json, math, warnings
import numpy as np
import pytest
from contactimpactbench.hybrid import Initial, baseline, solve, audit, read_trace, distributed_friction
from cib_a5.reference import reference, ReferenceConvergenceError
from cib_a5 import kelvin_a3
from scipy.integrate import IntegrationWarning
ROOT=Path(__file__).resolve().parents[1]
@pytest.fixture
def kelvin():
    return read_trace(ROOT/'results/kelvin.csv'),json.loads((ROOT/'results/kelvin.json').read_text())
@pytest.mark.parametrize('value',[float('nan'),float('inf'),-float('inf'),1e6,-1.])
def test_kelvin_reserved_patch(kelvin,value):
    rows,p=kelvin; rows[100]['D_patch']=value
    with pytest.raises(ValueError):audit(rows,p)
@pytest.mark.parametrize('field',['t','N','x1','w3','D_event'])
def test_nonfinite_trace(kelvin,field):
    rows,p=kelvin; rows[100][field]=float('nan')
    with pytest.raises(ValueError):audit(rows,p)
def test_missing_column(kelvin):
    rows,p=kelvin; del rows[100]['D_patch']
    with pytest.raises(ValueError):audit(rows,p)
def test_initial_memory():
    p=baseline(); y=Initial().state();y[7]=.001
    rows,_=kelvin_a3.solve(p.metadata(),y,2e-6)
    for row in rows:row['D_patch']=0.
    with pytest.raises(ValueError,match='initial Kelvin memory'):audit(rows,p)
@pytest.mark.parametrize('v,w',[((1,2,-3,4),(5,6)),((1,2),(3,4,5,6)),((1,2,-3),((1,2,3),)),((1,2,-3),(1,2,float('nan')))])
def test_separate_vector_shapes(v,w):
    with pytest.raises(ValueError):Initial(v,w).state()
@pytest.mark.parametrize('law',['A','B'])
@pytest.mark.parametrize('closure',['kelvin','distributed'])
def test_geometry_rk_stages(law,closure):
    p=baseline(law=law,closure=closure,mu=0,cn=0,pressure=.62*(40/.1201)**2/(2*math.pi*.12))
    with pytest.raises(ValueError,match='geometry'):solve(p,Initial((0,0,-40),(0,0,0)),.001)
@pytest.mark.parametrize('law',['A','B'])
@pytest.mark.parametrize('label',['kelvin','mixed'])
def test_geometry_external_trace(law,label):
    p=json.loads((ROOT/'results'/f'{label}.json').read_text());p['law']=law
    rows=read_trace(ROOT/'results'/f'{label}.csv');rows[100]['delta']=p['R']+1e-5
    with pytest.raises(ValueError,match='indentation'):audit(rows,p)
@pytest.mark.parametrize('q',[.99999999,1.,1.00000001])
def test_reference_transition(q):
    alpha=.01
    with warnings.catch_warnings():
        warnings.simplefilter('error',IntegrationWarning)
        ref=reference(q,alpha)
    got=distributed_friction(q,alpha,128)
    np.testing.assert_allclose((got-ref)/[1,1,1,1+q],0,atol=1e-8,rtol=0)
    assert abs(ref[3]+ref[0]+q*ref[2])/(1+q)<4e-11
def test_reference_failure_closed(monkeypatch):
    import cib_a5.reference as refmod
    def unreliable(*a,**kw):
        warnings.warn('not converged',IntegrationWarning)
        return 0.,1.
    monkeypatch.setattr(refmod,'quad',unreliable)
    with pytest.raises(ReferenceConvergenceError):refmod.reference(1.1,.01)
def test_public_namespace():
    import cib_a5,contactimpactbench.hybrid as hybrid
    assert hybrid.audit is cib_a5.audit and hybrid.solve is cib_a5.solve
    assert hybrid.__version__=='0.2.0rc2'
