import unittest,tempfile,copy,math
from project_cli import create_project,dispatch,verify_project
from test_physical_connections import panel,fixture
from hardware import model_hardware,export_hardware
from fabrication import plan_cut
from test_fabrication import inv,board,assign

def stacked():return create_project('AMOSTRA',parts=[panel('A',[0,0,0],80,60,12),panel('B',[0,0,12],80,60,18)])
def screw():return dict(id='F01',type='screw',parts=['A','B'],entry=[20,20,0],axis=[0,0,1],first_depth=12,shaft_diameter=3,clearance_diameter=3.2,pilot_diameter=2,length=23,head_diameter=6,head_height=2,tip_reserve=3)
def dowel():return dict(id='F02',type='dowel',parts=['A','B'],seam=[60,40,12],axis=[0,0,1],diameter=5,bore_diameter=5.1,embed_a=6,embed_b=8,extra_depth=1,tip_reserve=2)
def bracket():return dict(id='F03',type='bracket',parts=['A','B'],origin=[9,30,9],u=[1,0,0],v=[0,0,1],leg_u=20,leg_v=20,width=20,thickness=2)
class Tests(unittest.TestCase):
 def test_screw(self):
  p=stacked();old=copy.deepcopy(p);r=model_hardware(p,1,[screw()]);self.assertEqual(p,old);self.assertEqual(r['project']['revision'],2);self.assertEqual(len(r['project']['parts']),2);self.assertAlmostEqual(r['purchased_bom'][0]['thread_engagement_mm3']['B'],math.pi*5/4*11)
 def test_dowel(self):
  r=model_hardware(stacked(),1,[dowel()]);self.assertEqual(len(r['project']['parts'][0]['bores']),1);self.assertEqual(r['purchased_bom'][0]['thread_engagement_mm3'],{})
 def test_combined(self):self.assertEqual(len(model_hardware(stacked(),1,[screw(),dowel()])['purchased_bom']),2)
 def test_tip(self):
  s=screw();s['length']=30
  with self.assertRaises(ValueError):model_hardware(stacked(),1,[s])
 def test_edge(self):
  s=screw();s['entry']=[1,20,0]
  with self.assertRaises(ValueError):model_hardware(stacked(),1,[s])
 def test_wrong_depth(self):
  s=screw();s['first_depth']=11
  with self.assertRaises(ValueError):model_hardware(stacked(),1,[s])
 def test_wrong_pilot(self):
  s=screw();s['pilot_diameter']=3.5
  with self.assertRaises(ValueError):model_hardware(stacked(),1,[s])
 def test_duplicate(self):
  with self.assertRaises(ValueError):model_hardware(stacked(),1,[screw(),screw()])
 def test_revision(self):
  with self.assertRaises(ValueError):model_hardware(stacked(),2,[screw()])
 def test_overlap(self):
  s=screw();s['id']='F09'
  with self.assertRaises(ValueError):model_hardware(stacked(),1,[screw(),s])
 def test_bracket(self):
  r=model_hardware(fixture(),1,[bracket()]);self.assertEqual(len(r['purchased_bom']),1)
 def test_bracket_gap(self):
  b=bracket();b['origin'][0]=10
  with self.assertRaises(ValueError):model_hardware(fixture(),1,[b])
 def test_export(self):
  r=dispatch({'operation':'model_hardware','arguments':{'project':stacked(),'expected_revision':1,'hardware':[screw(),dowel()]}},'.');
  with tempfile.TemporaryDirectory() as d:
   x=export_hardware(r,d);self.assertEqual(x['reimported'],4);self.assertEqual(x['wood_solids'],2)
   with self.assertRaises(FileExistsError):export_hardware(r,d)
 def test_stale(self):
  r=model_hardware(stacked(),1,[screw()]);r['project']['parts'][0]['name']='changed'
  with tempfile.TemporaryDirectory() as d:
   with self.assertRaises(ValueError):export_hardware(r,d)
 def test_wood_cut(self):
  r=model_hardware(stacked(),1,[screw()]);p=r['project'];c=plan_cut(p,inv(board(w=120,h=120,t=12),board('B18',w=120,h=120,t=18)),assign(p),margin=0);self.assertEqual(c['placed'],2)
 def test_guide(self):
  from hardware_guide import export_hardware_guide
  from pathlib import Path
  r=model_hardware(stacked(),1,[screw(),dowel()]);
  with tempfile.TemporaryDirectory() as d:
   x=export_hardware_guide(r,d);self.assertTrue((Path(x['directory'])/'guia-ferragens.pdf').read_bytes().startswith(b'%PDF'))
 def test_audit(self):
  from connections import audit_delivery
  r=model_hardware(stacked(),1,[screw()]);p=r['project'];self.assertFalse(audit_delivery(p)['checks']['ferragens_atualizadas']);self.assertTrue(audit_delivery(p,hardware_result=r)['checks']['ferragens_atualizadas']);r['purchased_bom'][0]['quantity']=2;self.assertFalse(audit_delivery(p,hardware_result=r)['checks']['ferragens_atualizadas'])
if __name__=='__main__':unittest.main(verbosity=2)
