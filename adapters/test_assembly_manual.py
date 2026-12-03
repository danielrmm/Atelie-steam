import unittest, tempfile, copy, importlib.util
from pathlib import Path
from project_cli import dispatch
from test_visual_guide import sample, joint
from test_hardware import stacked, screw, dowel
from hardware import model_hardware
from connections import fingerprint, review_connections
from assembly_manual import review_assembly,export_assembly_manual

def step(title,ids):return dict(title=title,add=ids,instruction='Posicionar a seco nas interfaces indicadas.',check='Conferir alinhamento e acesso antes de fixar.')
def sequence():return [step('Base',['A']),step('Parede',['B']),step('Reforço',['C'])]
def records():return [dict(parts=['A','B'],method='cleat',rationale='Proposta de reforço interno.',reinforcements=['C'])]
class Tests(unittest.TestCase):
 def setUp(self):self.p=sample()
 def test_complete(self):
  r=review_assembly(self.p,sequence(),records(),['serra']);self.assertEqual(r['parts'],3);self.assertEqual(r['contact_count'],3);self.assertEqual(r['unreviewed_count'],2);self.assertEqual(r['stages'][-1]['present'],['A','B','C']);self.assertIn('grampos',r['stages'][-1]['missing_tools']);self.assertIn('não liberado',r['status']);self.assertEqual(r['project_sha256'],fingerprint(self.p));self.assertEqual(r['stages'][2]['contacts'][0]['stage'],3)
 def test_missing(self):
  with self.assertRaises(ValueError):review_assembly(self.p,sequence()[:-1])
 def test_duplicate(self):
  s=sequence();s[2]['add'].append('A')
  with self.assertRaises(ValueError):review_assembly(self.p,s)
 def test_unknown(self):
  s=sequence();s[2]['add']=['X']
  with self.assertRaises(ValueError):review_assembly(self.p,s)
 def test_empty_check(self):
  s=sequence();s[1]['check']=''
  with self.assertRaises(ValueError):review_assembly(self.p,s)
 def test_stale_report(self):
  r=review_connections(self.p,records(),[]);r['revision']=0
  with self.assertRaises(ValueError):review_assembly(self.p,sequence(),records(),[],connection_report=r)
 def test_false_report(self):
  r=review_connections(self.p,records(),[]);r['contacts'][0]['area_mm2']=0
  with self.assertRaises(ValueError):review_assembly(self.p,sequence(),records(),[],connection_report=r)
 def test_screw_missing(self):
  r=review_assembly(self.p,sequence(),[dict(parts=['A','B'],method='screw',rationale='proposta')]);self.assertTrue(any('pré-furo' in p for p in r['blockers']))
 def test_hardware(self):
  h=model_hardware(stacked(),1,[screw(),dowel()]);r=review_assembly(h['project'],[step('Primeira',['A']),step('Segunda',['B'])],hardware_result=h);self.assertEqual([a['id'] for a in r['stages'][1]['hardware']],['F01','F02']);self.assertEqual(len(r['preparation'][0]['bores']),2)
 def test_stale_hardware(self):
  h=model_hardware(stacked(),1,[screw()]);h['purchased_bom'][0]['quantity']=9
  with self.assertRaises(ValueError):review_assembly(h['project'],[step('Primeira',['A']),step('Segunda',['B'])],hardware_result=h)
 def test_unexplained_bores(self):
  p=model_hardware(stacked(),1,[screw()])['project'];r=review_assembly(p,[step('Primeira',['A']),step('Segunda',['B'])]);self.assertTrue(any('Furações espaciais' in v for v in r['blockers']))
 def test_details_unapproved(self):
  with tempfile.TemporaryDirectory() as t:
   with self.assertRaises(ValueError):export_assembly_manual(self.p,sequence(),t,details=[dict(stage=3,joint=joint())]);self.assertEqual(list(Path(t).iterdir()),[])
 def test_details_wrong_stage(self):
  with tempfile.TemporaryDirectory() as t:
   with self.assertRaises(ValueError):export_assembly_manual(self.p,sequence(),t,records(),details=[dict(stage=1,joint=joint())])
 @unittest.skipUnless(importlib.util.find_spec('vtk'),'VTK opcional ausente')
 def test_export(self):
  before=copy.deepcopy(self.p)
  with tempfile.TemporaryDirectory() as t:
   r=dispatch(dict(operation='export_assembly_manual',arguments=dict(project=self.p,stages=sequence(),records=records(),family=True,details=[dict(stage=3,joint=joint())])),t);d=Path(r['directory']);self.assertEqual(self.p,before);self.assertTrue((d/'manual-construtivo.pdf').read_bytes().startswith(b'%PDF'));self.assertEqual(len(r['sheets']),3);self.assertEqual(len(r['stages']),3);self.assertEqual(r['details'][0]['geometry']['glue_length_mm_approx'],[12.,12.]);self.assertTrue((d/'etapa-03.png').is_file())
   with self.assertRaises(FileExistsError):export_assembly_manual(self.p,sequence(),t)
if __name__=='__main__':unittest.main(verbosity=2)
