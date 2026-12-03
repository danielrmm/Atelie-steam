import copy, tempfile, unittest,importlib.util
from pathlib import Path
from pypdf import PdfReader
from print_templates import *
from builder_documents import *
from project_cli import create_project,dispatch
from test_workflow import brief,part

def demo():
    p=part();p.update(profile=[[0,0],[310,0],[310,130],[270,200],[0,200]],blank=[310,200,9],holes=[[75,50,5]],cutouts=[[[130,60],[190,60],[190,110],[130,110]]],bores=[dict(entry=[220,30,9],axis=[0,0,-1],diameter=4,depth=5),dict(entry=[250,30,0],axis=[0,0,1],diameter=4,depth=5),dict(entry=[0,80,4.5],axis=[1,0,0],diameter=3,depth=8)]);p=create_project('DEMO-DOC',parts=[p]);b=brief('DEMO-DOC');b['fields']['dimensions_mm']['value']=[320,210,20];book=dict(stages=[dict(title='Preparar painel',add=['P01'],instruction='Conferir contorno e apresentar a seco.',check='Conferir dimensões.')],inventory=dict(schema_version='1.0',revision=1,units='mm',stock=[dict(id='CH01',material='compensado',width=400,height=300,thickness=9,grain='none',status='usable',note='hipótese de teste')],tools=[]),assignments={'P01':dict(material='compensado',grain='none',rotate=True)},stock_basis='hypothetical',family=True,title='Painel demonstrativo');return p,b,book
class Tests(unittest.TestCase):
 def test_layout(self):
    r=tile_layout([[0,0],[310,0],[310,200],[0,200]]);self.assertEqual((r['columns'],r['rows']), (2,1));self.assertEqual(r['step_mm'],[165,220])
 def test_negative_coords(self):self.assertEqual(tile_layout([[-40,-30],[10,0],[10,30]])['lo'],[-40,-30])
 def test_overlap(self):self.assertRaises(ValueError,tile_layout,[[0,0],[1,0],[0,1]],0)
 def test_limit(self):self.assertRaises(ValueError,tile_layout,[[0,0],[100000,0],[0,100000]])
 def test_drilling(self):
    p,b,k=demo();r=drilling_map(p['parts'][0]);self.assertEqual([x['face'] for x in r],['A/B','B','A','other']);self.assertEqual(r[1]['local_uv_mm'],[220,30]);self.assertEqual(r[2]['depth_mm'],5);self.assertIsNone(r[3]['local_uv_mm'])
 def test_tiles(self):
    p,b,k=demo()
    with tempfile.TemporaryDirectory() as t:
      r=dispatch(dict(operation='export_print_templates',arguments=dict(project=p)),t);d=Path(r['directory']);pages=PdfReader(d/'P01.pdf').pages;self.assertEqual(len(pages),4);self.assertAlmostEqual(float(pages[0].mediabox.width),210*mm,places=3);self.assertAlmostEqual(float(pages[0].mediabox.height),297*mm,places=3);self.assertEqual(r['parts'][0]['faces'],['B','A']);self.assertEqual(r['project_sha256'],fingerprint(p));self.assertRaises(FileExistsError,export_print_templates,p,t)
 def test_invalid_ids(self):
    p,b,k=demo()
    with tempfile.TemporaryDirectory() as t:self.assertRaises(ValueError,export_print_templates,p,t,['P01','P01'])
 def test_plan_missing(self):
    r=review_execution_plan([{}]);self.assertIsNone(r['priced_subtotal_brl']);self.assertEqual(r['missing_time_stages'],[1])
 def test_cost(self):
    r=review_execution_plan([{}],dict(purchases=[dict(item='madeira',quantity=2,unit='un',unit_price_brl=12.5,basis='teste hipotético'),dict(item='cola',quantity=1,unit='un',unit_price_brl=None,basis='não cotado')]));self.assertEqual(r['priced_subtotal_brl'],25);self.assertEqual(r['unpriced_items'],['cola'])
 def test_bad_price(self):self.assertRaises(ValueError,review_execution_plan,[{}],dict(purchases=[dict(item='madeira',quantity=2,unit='un',unit_price_brl=-1,basis='teste')]))
 def test_child(self):
    s=dict(stage=1,minutes=10,basis='hipótese',adult='cortar',child='drill');self.assertRaises(ValueError,review_execution_plan,[{}],dict(steps=[s]),True);s['child']='draw_ideas';self.assertRaises(ValueError,review_execution_plan,[{}],dict(steps=[s]),False);self.assertEqual(review_execution_plan([{}],dict(steps=[s]),True)['minutes_known'],10)
 def test_inconsistent_records(self):
    from test_construction_design import case,catalog
    from construction_design import review_construction
    p,b,m,d,f=case();r=review_construction(b,p,m,d,f,catalog());from builder_documents import _consistent
    book=dict(assignments={x['id']:dict(material='compensado') for x in p['parts']},records=[])
    self.assertRaises(ValueError,_consistent,p,book,{},r)
 def test_overlap_too_small(self):self.assertRaises(ValueError,tile_layout,[[0,0],[310,0],[0,100]],5)
 def test_bad_brief(self):
    p,b,k=demo();b['class_choice']['confirmed_by_user']=False
    with tempfile.TemporaryDirectory() as t:self.assertRaises(ValueError,export_builder_documents,p,b,k,t)
 def test_bad_tools(self):
    p,b,k=demo();k['available_tools']=['inventado']
    with tempfile.TemporaryDirectory() as t:self.assertRaises(ValueError,export_builder_documents,p,b,k,t)
 def test_stale_history(self):
    p,b,k=demo()
    with tempfile.TemporaryDirectory() as t:self.assertRaises(ValueError,export_builder_documents,p,b,k,t,previous_project=p)
 @unittest.skipUnless(importlib.util.find_spec('vtk'),'VTK opcional ausente')
 def test_export(self):
    p,b,k=demo()
    with tempfile.TemporaryDirectory() as t:
      r=dispatch(dict(operation='export_builder_documents',arguments=dict(project=p,brief=b,book=k)),t);d=Path(r['directory']);self.assertTrue(r['audit']['document_integrity']);self.assertFalse(r['fabrication_released']);self.assertEqual(r['maturity'],'M2');self.assertEqual(r['template_pages'],4);self.assertTrue(audit_builder_documents(p,d)['document_integrity']);self.assertIn('triagem técnica não fornecida',r['blockers']);(d/'mapa-furacao.pdf').unlink();self.assertFalse(audit_builder_documents(p,d)['document_integrity'])
if __name__=='__main__':unittest.main(verbosity=2)
