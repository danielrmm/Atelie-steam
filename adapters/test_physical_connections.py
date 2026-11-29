import unittest, copy, tempfile
from project_cli import create_project, dispatch, verify_project, export_project
from physical_connections import model_connections, plan_cleat_stock
from fabrication import plan_cut
from test_fabrication import board,inv,assign
from connections import audit_delivery,review_connections

def panel(id,origin,w,h,t,u=[1,0,0],n=[0,0,1]):return dict(id=id,name=id,origin=origin,profile=[[0,0],[w,0],[w,h],[0,h]],thickness=t,blank=[w,h,t],u=u,normal=n)
def fixture():return create_project('DEMO',parts=[panel('A',[0,0,0],90,100,9),panel('B',[0,0,9],100,60,9,[0,1,0],[1,0,0])])
def cleat():return dict(id='S01',parts=['A','B'],origin=[9,10,9],size=[12,80,12],rationale='Reforço nominal interno')
class Tests(unittest.TestCase):
 def test_model(self):
  p=fixture();old=copy.deepcopy(p);r=model_connections(p,1,[cleat()]);self.assertEqual(p,old);self.assertEqual(r['project']['revision'],2);self.assertEqual(r['reinforcements'][0]['contact_areas_mm2'],[960,960]);self.assertEqual(verify_project(r['project'])['parts'],3)
 def test_conflict(self):
  with self.assertRaises(ValueError):model_connections(fixture(),2,[cleat()])
 def test_overlap(self):
  c=cleat();c['origin'][0]=8
  with self.assertRaises(ValueError):model_connections(fixture(),1,[c])
 def test_gap(self):
  c=cleat();c['origin'][0]=10
  with self.assertRaises(ValueError):model_connections(fixture(),1,[c])
 def test_duplicate(self):
  with self.assertRaises(ValueError):model_connections(fixture(),1,[cleat(),cleat()])
 def test_section(self):
  c=cleat();c['size'][0]=13
  with self.assertRaises(ValueError):model_connections(fixture(),1,[c])
 def test_hole(self):
  r=model_connections(fixture(),1,[cleat()],[dict(part='A',center=[15,30],diameter=3,purpose='clearance')]);self.assertEqual(r['project']['parts'][0]['holes'],[[15,30,1.5]])
 def test_bad_hole(self):
  with self.assertRaises(ValueError):model_connections(fixture(),1,[],[dict(part='A',center=[0,30],diameter=3,purpose='clearance')])
 def test_stock_and_stale(self):
  p=fixture();r=model_connections(p,1,[cleat()]);q=r['project'];a=assign(q);a['S01']['material']='pine';i=inv(board(w=150,h=250,t=9),board('BAR',w=12,h=100,t=12,material='pine'));cut=plan_cut(q,i,a,margin=0);self.assertEqual(cut['placed'],3);self.assertFalse(audit_delivery(p,cut,r['connection_report'])['checks']['plano_corte_atual']);self.assertTrue(audit_delivery(q,cut,r['connection_report'])['checks']['todas_pecas_alocadas'])
 def test_linear_stock(self):
  r=model_connections(fixture(),1,[cleat()]);p=plan_cleat_stock(r,[dict(id="BAR",section_mm=12,length_mm=110)]);self.assertEqual(p["placed"],1);self.assertEqual(p["stock"][0]["remaining_mm"],13);self.assertEqual(plan_cleat_stock(r,[dict(id="BAR",section_mm=15,length_mm=110)])["unplaced"],["S01"])
 def test_linear_stock_too_short(self):
  r=model_connections(fixture(),1,[cleat()]);self.assertEqual(plan_cleat_stock(r,[dict(id="BAR",section_mm=12,length_mm=90)])["placed"],0)
 def test_dispatch_export(self):
  with tempfile.TemporaryDirectory() as d:
   r=dispatch({'operation':'model_connections','arguments':{'project':fixture(),'expected_revision':1,'cleats':[cleat()]}},d);x=export_project(r['project'],d);self.assertEqual(x['verification']['reimported'],3)
if __name__=='__main__':unittest.main(verbosity=2)
