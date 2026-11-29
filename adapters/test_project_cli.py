import unittest, tempfile, copy, json, subprocess, sys
from pathlib import Path
from project_cli import create_project, modify_project, verify_project, export_project
from jsonschema import ValidationError
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.p=create_project('DEMO',parameters={})
    def test_nominal(self): self.assertEqual(verify_project(self.p)['parts'],7)
    def test_revision(self):
        q=modify_project(self.p,1,{'w':520});self.assertEqual(q['revision'],2);self.assertEqual(q['parameters']['w'],520);self.assertEqual(self.p['parameters']['w'],450);self.assertNotEqual(q['parts'],self.p['parts'])
    def test_conflict(self):
        with self.assertRaises(ValueError):modify_project(self.p,2,{'w':500})
    def test_invalid(self):
        with self.assertRaises(ValueError):modify_project(self.p,1,{'w':10})
    def test_units(self):
        with self.assertRaises(ValidationError):verify_project(dict(self.p,units='cm'))
    def test_divergence(self):
        q=copy.deepcopy(self.p);q['parameters']['w']=500
        with self.assertRaises(ValueError):verify_project(q)
    def test_unsafe_id(self):
        with self.assertRaises(ValidationError):create_project('../bad',parameters={})
    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=export_project(self.p,tmp);self.assertEqual(r['verification']['reimported'],7);self.assertIn('montagem.step',r['files']);self.assertIn('revision.json',r['files'])
            with self.assertRaises(FileExistsError):export_project(self.p,tmp)
    def test_freeform(self):
        p=create_project('FREE',parts=[self.p['parts'][0]]);self.assertEqual(verify_project(p)['parts'],1)
        q=modify_project(p,1,{'parts':[self.p['parts'][0],self.p['parts'][2]]});self.assertEqual(verify_project(q)['parts'],2)
    def test_interference(self):
        a=self.p['parts'][0]
        with self.assertRaises(ValueError):create_project('BAD',parts=[a,dict(a,id='OTHER')])
    def test_cli_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'request.json';p.write_text('{"operation":"bad"}');r=subprocess.run([sys.executable,str(Path(__file__).with_name('project_cli.py')),str(p)],capture_output=True,text=True);self.assertEqual(r.returncode,1);self.assertFalse(json.loads(r.stdout)['ok'])
if __name__=='__main__':unittest.main(verbosity=2)
