import copy,unittest
from reference_library import *
from project_cli import create_project,dispatch,modify_project
from connections import fingerprint

def record(id='R1',url='https://example.org/a',selection='candidate'):
 return dict(id=id,title='Casa de madeira',url=url,author=None,source='Exemplo sintético',category='marcenaria',subcategory='miniatura',complexity='baixa',child_participation='supervisionada',license='unknown',access='snippet',checked_on='2026-12-03',selection=selection,materials=['compensado'],techniques=[],components=[],applications=[],related_projects=['TEST'] if selection=='used' else [],notes='',claims=[dict(field='materiais',origin='source',text='compensado',locator='trecho de busca',scope='snippet')])
def alt(id,rating):return dict(id=id,description='Alternativa sintética',references=['R1'],criteria={k:dict(rating=rating if k=='seguranca' else 'unknown',reason='avaliar') for k in CRITERIA})
class Tests(unittest.TestCase):
 def test_search(self):
  r=plan_reference_search(['casa madeira'],['wood house'],'marcenaria');self.assertEqual(r['sources'][0]['id'],'instructables');self.assertTrue(any(q['language']=='pt' for q in r['queries']));self.assertTrue(any(q['language']=='en' for q in r['queries']))
 def test_bad_terms(self):
  with self.assertRaises(ValueError):plan_reference_search([],['wood'],'marcenaria')
 def test_registry(self):self.assertEqual(len({s['id'] for s in registry()['sources']}),len(registry()['sources']))
 def test_source(self):self.assertEqual(validate_reference(record())['claims'],1)
 def test_unavailable(self):
  r=record();r['access']='unavailable'
  with self.assertRaises(ValueError):validate_reference(r)
 def test_snippet(self):
  r=record();del r['claims'][0]['scope']
  with self.assertRaises(ValueError):validate_reference(r)
 def test_estimate(self):
  r=record();r['claims'][0]['origin']='estimate'
  with self.assertRaises(ValueError):validate_reference(r)
 def test_url(self):
  with self.assertRaises(ValueError):validate_reference(record(url='file:///etc/passwd'))
 def test_tracking(self):self.assertEqual(url_key('https://example.org/a?v=2&utm_source=x#y'),'https://example.org/a?v=2')
 def test_catalog(self):self.assertEqual(catalog_references([record(),record('R2','https://example.org/b','used')])['count'],1)
 def test_duplicate(self):
  with self.assertRaises(ValueError):catalog_references([record('R1',selection='selected'),record('R2','https://example.org/a?utm_source=x','selected')])
 def test_repeat(self):
  r=record(selection='selected');self.assertEqual(catalog_references([r],existing=[r])['count'],1)
 def test_filter(self):self.assertEqual(len(search_reference_catalog([record(selection='selected')],'madeira compensado')),1)
 def test_used_without_project(self):
  r=record(selection='used');r['related_projects']=[]
  with self.assertRaises(ValueError):catalog_references([r])
 def test_safety(self):
  r=compare_reference_solutions([record()],[alt('A','unfavorable'),alt('B','unknown')]);self.assertEqual([x['disposition'] for x in r['alternatives']],['blocked','needs_safety_review'])
 def test_comparison_missing(self):
  a=alt('A','unknown');del a['criteria']['custo']
  with self.assertRaises(ValueError):compare_reference_solutions([record()],[a,alt('B','unknown')])
 def test_handoff(self):
  p=create_project('TEST',parameters={});d=dict(decision='adaptar',rationale='estudo',pending='ensaio',references=['R1'],parts=[p['parts'][0]['id']]);r=link_reference_decisions(p,[record()],[d]);self.assertEqual(r['project_sha256'],fingerprint(p));self.assertNotEqual(r['project_sha256'],fingerprint(modify_project(p,1,{'w':460})))
 def test_dispatch(self):self.assertEqual(dispatch({'operation':'validate_reference','arguments':{'record':record()}},'.')['id'],'R1')
if __name__=='__main__':unittest.main(verbosity=2)
