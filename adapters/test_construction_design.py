import unittest,copy
from functools import lru_cache
from construction_design import *
from test_physical_connections import fixture,cleat
from physical_connections import model_connections
from test_hardware import stacked,screw,dowel
from hardware import model_hardware
from test_workflow import brief
from project_cli import dispatch

def material(p):return dict(material='compensado',source_kind='measured',basis='medição simulada para teste',catalog_id=None,stock_status='measured',actual_thickness_mm=p['blank'][2],thickness_tol_mm=.15,cut_mode='fixed',allowance_mm=0)
def material_map(p):return {x['id']:material(x) for x in p['parts']}
def catalog():
    c=load_material_catalog()
    for i in c['items']:i['availability']='quoted' # simulated test only
    return c

def term(id,n,minus,plus,sign=1):return dict(id=id,nominal=n,minus=minus,plus=plus,sign=sign,basis='hipótese de teste')
def fit(id,parts,project=None):
    project=project or model_connections(fixture(),1,[cleat()])['project'];rows={x['id']:x for x in project['parts']};a,b=parts;ai=1 if a=='A' and 'S01' in rows else 0;bi=0;na=rows[a]['blank'][ai];nb=rows[b]['blank'][bi];diff=na-nb
    return dict(id=id,parts=parts,terms=[term('a',na,.1,.1),term('b',nb,.1,.1,-1)],limits=[diff-.3,diff+.3],basis='diferença nominal entre dimensões brutas vinculadas; critério demonstrativo',measurement_step='Conferir as duas dimensões e a diferença antes da montagem',bindings={'a':{'part':a,'blank_axis':ai},'b':{'part':b,'blank_axis':bi}})
def decision(parts,method='glue',rein=None):return dict(parts=parts,method=method,function='união de amostra',rationale='teste de ligação, não estrutural',tools=['esquadro','grampos'],procedure='Conferir contato a seco e prensar conforme fabricante.',inspection='Conferir esquadro, aderência e folgas.',spec=dict(adhesive_id='TEKBOND-MADEIRA-100',surface_preparation='superfícies limpas e compatíveis',pressing='prensar conforme ficha técnica',cure='seguir ficha e condições reais',reinforcements=rein or []))
@lru_cache(maxsize=1)
def _case():
    p=model_connections(fixture(),1,[cleat()])['project'];b=brief(p['project_id']);d=[decision(['A','B'],'cleat',['S01']),decision(['A','S01']),decision(['B','S01'])];return p,b,material_map(p),d,[fit('F'+str(i),x['parts']) for i,x in enumerate(d)]
def case():return copy.deepcopy(_case())
class Tests(unittest.TestCase):
 def test_catalog(self):self.assertEqual(len(search_material_catalog('sheet','MDF',12)['items']),1)
 def test_catalog_duplicate(self):
  c=catalog();c['items'].append(c['items'][0]);self.assertRaises(ValueError,validate_material_catalog,c)
 def test_catalog_url(self):
  c=catalog();c['items'][0]['source']='fake';self.assertRaises(ValueError,validate_material_catalog,c)
 def test_stack(self):
  r=tolerance_stack([term('a',20,.2,.3),term('b',19,.1,.4,-1)],[.3,1.5]);self.assertEqual((r['min_mm'],r['max_mm']),(.4,1.4));self.assertTrue(r['within_limits'])
 def test_stack_failure(self):self.assertFalse(tolerance_stack([term('a',20,1,1),term('b',19,1,1,-1)],[0,2])['within_limits'])
 def test_stack_invalid(self):self.assertRaises(ValueError,tolerance_stack,[term('a',1,2,0)],[0,1])
 def test_length(self):
  r=select_screw_candidates(catalog(),12,25,.2,.3,15,4,4,.1,'critério simulado');x=next(x for x in r['candidates'] if x['length_mm']==30);self.assertTrue(x['length_compatible']);self.assertEqual(x['tip_reserve_min_mm'],6.4)
 def test_tip(self):self.assertFalse(any(x['length_compatible'] for x in select_screw_candidates(catalog(),12,18,.2,.3,15,4,4,.1,'critério simulado')['candidates']))
 def test_full(self):
  p,b,m,d,f=case();r=review_construction(b,p,m,d,f,catalog());self.assertEqual(r['maturity'],'M3');self.assertEqual(r['decided_count'],3);self.assertFalse(r['fabrication_released']);self.assertEqual(r['blockers'],[])
 def test_missing(self):
  p,b,m,d,f=case();r=review_construction(b,p,m,d[:1],f,catalog());self.assertEqual(r['maturity'],'M2');self.assertEqual(len(r['undecided']),2)
 def test_tools(self):
  p,b,m,d,f=case();b['fields']['tools']['value'].remove('grampos');r=review_construction(b,p,m,d,f,catalog());self.assertTrue(any('grampos' in x for x in r['blockers']))
 def test_too_thick(self):
  p,b,m,d,f=case();m['A']['actual_thickness_mm']=10;self.assertFalse(review_construction(b,p,m,d,f,catalog())['specification_complete'])
 def test_stock(self):
  p,b,m,d,f=case();m['A']['stock_status']='unconfirmed';self.assertFalse(review_construction(b,p,m,d,f,catalog())['specification_complete'])
 def test_no_reserve(self):
  p,b,m,d,f=case();m['A']['cut_mode']='fit_on_assembly';self.assertFalse(review_construction(b,p,m,d,f,catalog())['specification_complete'])
 def test_fit(self):
  p,b,m,d,f=case();f[0]['limits']=[2,3];self.assertFalse(review_construction(b,p,m,d,f,catalog())['specification_complete'])
 def test_no_fit(self):
  p,b,m,d,f=case();self.assertFalse(review_construction(b,p,m,d,[],catalog())['specification_complete'])
 def test_missing_reinforcement(self):
  p,b,m,d,f=case();d[0]['spec']['reinforcements']=[];self.assertFalse(review_construction(b,p,m,d,f,catalog())['specification_complete'])
 def test_wrong_pair(self):
  p,b,m,d,f=case();d[0]['parts']=['X','Y'];self.assertRaises(ValueError,review_construction,b,p,m,d,f,catalog())
 def test_duplicate(self):
  p,b,m,d,f=case();self.assertRaises(ValueError,review_construction,b,p,m,d+[d[0]],f,catalog())
 def test_adhesive_unconfirmed(self):
  p,b,m,d,f=case();self.assertFalse(review_construction(b,p,m,d,f)['specification_complete'])
 def test_screw_record(self):
  p=stacked();s=screw();h=model_hardware(p,1,[s]);q=h['project'];b=brief(q['project_id']);b['fields']['tools']['value']+=['furadeira','parafusadeira'];c=catalog();c['items'].append(dict(id='SIM-3X23',kind='screw',label='simulação',manufacturer='simulado',source='https://example.invalid/teste',basis='dados exclusivamente de teste',availability='quoted',diameter_mm=3,length_mm=23));d=decision(['A','B']);d.update(method='screw',spec=dict(hardware_ids=['F01'],catalog_id='SIM-3X23',installation_basis='simulação; parâmetros nominais',min_edge_mm=5,min_spacing_mm=10,length_convention='under_head',tip_reserve_mm=3));r=review_construction(b,q,material_map(q),[d],[fit('F',['A','B'],q)],c,h);self.assertTrue(r['hardware_verified']);self.assertFalse(r['specification_complete']);self.assertEqual(r['decided_count'],1);d['spec']['min_edge_mm']=30;r=review_construction(b,q,material_map(q),[d],[fit('F',['A','B'],q)],c,h);self.assertTrue(any('borda' in x for x in r['blockers']));h['purchased_bom'][0]['quantity']=99;self.assertRaises(ValueError,review_construction,b,q,material_map(q),[d],[],c,h)
 def test_stale_fit(self):
  p,b,m,d,f=case();f[0]['terms'][0]['nominal']+=1;self.assertRaises(ValueError,review_construction,b,p,m,d,f,catalog())
 def test_unbound_fit(self):
  p,b,m,d,f=case();f[0]['bindings'].pop('b');self.assertFalse(review_construction(b,p,m,d,f,catalog())['specification_complete'])
 def test_candidates(self):
  p,b,m,d,f=case();r=propose_connection_methods(b,p);row=next(c for c in r['contacts'] if c['parts']==['A','B']);self.assertTrue(any(x['method']=='cleat' and x['reinforcement_candidates']==['S01'] for x in row['candidates']))
 def test_guarded_construction(self):
  from workflow import run_workflow
  import tempfile
  p,b,m,d,f=case();req=dict(operation='review_construction',arguments=dict(brief=b,project=p,materials=m,decisions=d,fit_checks=f,catalog=catalog()));
  with tempfile.TemporaryDirectory() as tmp:
   r=run_workflow(b,req,tmp,timeout=60);self.assertEqual(r['status'],'completed_preliminary');self.assertEqual(r['maturity']['maturity'],'M3');self.assertTrue(all(c['ok'] for c in r['calls']))
 def test_guarded_book_block(self):
  from workflow import run_workflow
  import tempfile
  p,b,m,d,f=case();req=dict(operation='export_fabrication_book',arguments=dict(project=p));
  with tempfile.TemporaryDirectory() as tmp:
   r=run_workflow(b,req,tmp,timeout=60,require_construction=True);self.assertEqual(r['status'],'blocked_construction');self.assertFalse(any(c['operation']=='export_fabrication_book' for c in r['calls']))
 def test_dispatch(self):self.assertEqual(len(dispatch({'operation':'search_material_catalog','arguments':{'kind':'adhesive'}},'.')['items']),1)
if __name__=='__main__':unittest.main(verbosity=2)
