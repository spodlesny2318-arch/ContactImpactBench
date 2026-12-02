import copy, json, unittest
from dataclasses import replace
from pathlib import Path
import numpy as np
from scipy.special import beta
from cib_a5 import Model,Initial,baseline,solve,audit,patch,distributed_friction
from cib_a5.io import read_trace
ROOT=Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
    def test_invalid_parameters(self):
        for kwargs in [dict(m=-1),dict(R=0),dict(I=float('nan')),dict(mu=-.1),dict(cn=-1),dict(pressure=0),dict(law='C'),dict(closure='bad'),dict(kt=0),dict(ct=0)]:
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):replace(baseline(),**kwargs)
    def test_no_double_count(self):
        with self.assertRaises(ValueError):replace(baseline(),closure='distributed')
    def test_full_rest_is_unsupported(self):
        with self.assertRaises(ValueError):patch([0,0],0,.02,100,.5,0)
    def test_pure_slide(self):
        F,M,D=patch([3,4],0,.04,100,.2,.75);np.testing.assert_allclose(F,[-12,-16],atol=1e-12);self.assertEqual(M,0);self.assertAlmostEqual(D,100)
    def test_pure_spin(self):
        F,M,D=patch([0,0],-10,.04,100,.2,.75);np.testing.assert_allclose(F,[0,0]);self.assertAlmostEqual(M,.8*1.75*beta(1.5,1.75));self.assertAlmostEqual(D,10*M)
    def test_rotation_covariance(self):
        angle=.71;Q=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]]);s=np.array([1.2,-2.1]);F,M,D=patch(s,100,.05,300,.2,.5);F2,M2,D2=patch(Q@s,100,.05,300,.2,.5);np.testing.assert_allclose(F2,Q@F,atol=1e-12);self.assertAlmostEqual(M2,M);self.assertAlmostEqual(D2,D)
    def test_spin_reversal(self):
        F,M,D=patch([3,4],100,.05,300,.2,.5);F2,M2,D2=patch([3,4],-100,.05,300,.2,.5);np.testing.assert_allclose(F,F2);self.assertAlmostEqual(M,-M2);self.assertAlmostEqual(D,D2)
    def test_q1(self):
        f=distributed_friction(1,0,64);np.testing.assert_allclose(f,[-8/(3*np.pi),0,-8/(9*np.pi),32/(9*np.pi)],atol=1e-9)
    def test_pressure_profile(self):
        self.assertGreater(abs(patch([0,0],10,.04,100,.2,0)[1]),abs(patch([0,0],10,.04,100,.2,2)[1]))
    def test_slide_impulse(self):
        p=baseline(closure='distributed',mu=.12);r,_=solve(p,Initial((8,0,-4),(0,0,0)),20e-6);e=r[-2];dv=e['vz']+4
        self.assertAlmostEqual(e['vx'],8-p.mu*dv,places=10);self.assertAlmostEqual(e['w2'],p.mu*p.R*p.m/p.I*dv,places=10)
    def test_no_friction(self):
        p=baseline(closure='distributed',mu=0);i=Initial((1,2,-4),(2,3,4));r,_=solve(p,i,20e-6);e=r[-2];self.assertEqual([e[k] for k in ('vx','vy','w1','w2','w3')],[1,2,2,3,4]);self.assertEqual(e['D_event'],0)
    def test_reject_stop(self):
        p=baseline(closure='distributed',mu=.8)
        with self.assertRaisesRegex(ValueError,'zero slip|whole-patch rest'):solve(p,Initial((.1,0,-4),(0,0,0)),20e-6)
    def test_normal_exact(self):
        p=Model(.9,.08,.004,62000,0,0,closure='distributed');r,_=solve(p,Initial((0,0,-2),(0,0,0)),100e-6);self.assertLess(abs(r[-2]['t']-np.pi*np.sqrt(p.m/(2*np.pi*p.R*p.pressure))),1e-9);self.assertAlmostEqual(r[-2]['vz'],2,places=6)
    def test_kelvin_hidden_reset(self):
        p=json.loads((ROOT/'results/kelvin.json').read_text());r=read_trace(ROOT/'results/kelvin.csv');r[-2]['D_event']=0;rep=audit(r,p);self.assertIn('event_energy',rep['flag_codes'])
    def test_dist_mutations(self):
        p=json.loads((ROOT/'results/mixed.json').read_text());r=read_trace(ROOT/'results/mixed.csv');i=len(r)//2
        for change,code in [('force','patch_power_identity'),('moment','negative_patch_dissipation'),('event','forbidden_event_budget'),('velocity','velocity_jump')]:
            s=copy.deepcopy(r)
            if change=='force':s[i]['Fx']+=10
            elif change=='moment':s[i]['M']=-abs(s[i]['M'])*-10
            elif change=='event':s[-2]['D_event']=.001
            else:s[-2]['vz']+=.01
            rep=audit(s,p);self.assertEqual(rep['status'],'FAIL',change)
    def test_missing_event(self):
        p=json.loads((ROOT/'results/slide.json').read_text());r=read_trace(ROOT/'results/slide.csv');del r[-3]
        with self.assertRaises(ValueError):audit(r,p)
if __name__=='__main__':unittest.main()
