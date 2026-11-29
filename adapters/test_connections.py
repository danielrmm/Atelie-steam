import unittest, tempfile, copy
from pathlib import Path
from connections import planar_contacts, review_connections, audit_delivery, fingerprint
from project_cli import create_project, modify_project, dispatch
from test_fabrication import inv,board,assign,plan

def panel(id,o,a=40,b=30,t=9):return dict(id=id,name=id,profile=[[0,0],[a,0],[a,b],[0,b]],origin=o,u=[1,0,0],normal=[0,0,1],thickness=t,blank=[a,b,t])
def pair():return create_project('DEMO',parts=[panel('A',[0,0,0]),panel('B',[0,0,9])])
def rec(method='glue'):return dict(parts=['A','B'],method=method,rationale='Amostra preliminar')
class Tests(unittest.TestCase):
 def test_area(self):self.assertAlmostEqual(planar_contacts(pair())[0]['area_mm2'],1200)
 def test_partial(self):self.assertAlmostEqual(planar_contacts(create_project('X',parts=[panel('A',[0,0,0]),panel('B',[20,0,9])]))[0]['area_mm2'],600)
 def test_edge_not_face(self):self.assertEqual(planar_contacts(create_project('X',parts=[panel('A',[0,0,0]),panel('B',[40,0,9])])),[])
 def test_gap(self):self.assertEqual(planar_contacts(create_project('X',parts=[panel('A',[0,0,0]),panel('B',[0,0,9.1])])),[])
 def test_missing(self):self.assertEqual(review_connections(pair())['unreviewed_count'],1)
 def test_tools(self):self.assertEqual(review_connections(pair(),[rec()],['esquadro'])['contacts'][0]['missing_tools'],['grampos'])
 def test_bad_pair(self):
  with self.assertRaises(ValueError):review_connections(pair(),[dict(parts=['A','Z'],method='glue',rationale='x')])
 def test_duplicate(self):
  with self.assertRaises(ValueError):review_connections(pair(),[rec(),rec()])
 def test_cleat_unmodeled(self):self.assertIn('sarrafo não modelado',review_connections(pair(),[rec('cleat')])['contacts'][0]['limitations'][-1])
 def test_cleat_bad_support(self):
  p=create_project('X',parts=[panel('A',[0,0,0]),panel('B',[0,0,9]),panel('C',[100,0,0])]);r=rec('cleat');r['reinforcements']=['C']
  with self.assertRaises(ValueError):review_connections(p,[r])
 def test_current_and_stale(self):
  p=pair();c=review_connections(p,[rec()]);cut=plan(p,inv(board(w=150,h=150,t=9)));a=audit_delivery(p,cut,c);self.assertTrue(all(a['checks'].values()));self.assertEqual(a['status'],'preliminar')
  p2=modify_project(p,1,{'parts':p['parts']});self.assertFalse(audit_delivery(p2,cut,c)['checks']['plano_corte_atual']);q=copy.deepcopy(p);q['parts'][0]['name']='changed';self.assertNotEqual(fingerprint(p),fingerprint(q));self.assertFalse(audit_delivery(q,cut,c)['checks']['conexoes_atualizadas'])
 def test_incomplete(self):self.assertFalse(audit_delivery(pair())['checks']['todas_pecas_alocadas'])
 def test_export(self):
  with tempfile.TemporaryDirectory() as d:
   req={'operation':'export_connection_guide','arguments':{'project':pair(),'records':[rec()]}};r=dispatch(req,d);self.assertEqual(r['files'],['conexoes.json','guia-conexoes.pdf']);self.assertTrue((Path(r['directory'])/'guia-conexoes.pdf').read_bytes().startswith(b'%PDF'))
   with self.assertRaises(FileExistsError):dispatch(req,d)
if __name__=='__main__':unittest.main(verbosity=2)
