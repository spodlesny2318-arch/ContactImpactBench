import json, unittest
from pathlib import Path
from cib_a5 import baseline,audit
from cib_a5.hcea import audit as balance_only
from cib_a5.io import read_trace
ROOT=Path(__file__).resolve().parents[1]
CASES={
 'V1':baseline(law='B',pressure=39500,zeta=.22,m=.46,R=.10,I=.0031,mu=.39,cn=2100),
 'V2':baseline(law='A',pressure=68500,zeta=.37,m=.69,R=.13,I=.0075,mu=.47,cn=2900),
 'V3':baseline(law='B',pressure=92000,zeta=.15,m=.86,R=.15,I=.012,mu=.30,cn=4100)}
class TestConstitutive(unittest.TestCase):
    def test_coherent_clients(self):
        for case,p in CASES.items():
            for label in ('correct','zero','half'):
                with self.subTest(case=case,label=label):
                    rows=read_trace(ROOT/'evidence'/f'{case}_{label}.csv')
                    self.assertTrue(balance_only(rows,p.metadata())['status'].startswith('PASS'))
                    report=audit(rows,p)
                    if label=='correct': self.assertEqual(report['status'],'PASS_DECLARED_RESET')
                    else:
                        self.assertEqual(report['status'],'FAIL')
                        self.assertIn('K_spin_equality',report['flag_codes'])
    def test_event_policy_mismatch(self):
        for label in ('kelvin','mixed'):
            with self.subTest(label=label):
                p=json.loads((ROOT/'results'/f'{label}.json').read_text())
                p['event_policy']='zero_storage' if label=='kelvin' else 'declared_reset'
                with self.assertRaisesRegex(ValueError,'event_policy'):
                    audit(read_trace(ROOT/'results'/f'{label}.csv'),p)
