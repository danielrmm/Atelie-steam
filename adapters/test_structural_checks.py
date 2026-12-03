import copy,math,tempfile,unittest
from functools import lru_cache
from project_cli import create_project,dispatch
from test_workflow import brief
from structural_checks import *
from safety_geometry import review_safety_geometry

def panel(id,w,d,t,o):return dict(id=id,name=id,profile=[[0,0],[w,0],[w,d],[0,d]],thickness=t,origin=o,u=[1,0,0],normal=[0,0,1],blank=[w,d,t])
def density(n=600,status='assumption'):return dict(kg_m3=n,basis='hipótese de ensaio computacional; não propriedade medida',status=status)
@lru_cache(None)
def _fixture():return create_project('DEMO-STATIC',parts=[panel('BASE',100,100,10,[0,0,0]),panel('TOP',50,50,100,[25,25,10])])
def fixture():return copy.deepcopy(_fixture())
def densities(p):return {x['id']:density() for x in p['parts']}
def self_case():return dict(id='SELF',kind='self_weight',basis='peso próprio demonstrativo',forces=[])
def push(n=1):return dict(id='PUSH',kind='foreseeable_misuse',basis='força hipotética, não requisito de norma',forces=[dict(part='TOP',point_mm=[75,50,100],force_N=[n,0,0],basis='força horizontal no topo')])
def args(p=None):
 p=p or fixture();return dict(project=p,densities=densities(p),supports=['BASE'],load_cases=[self_case(),push()],support_basis='base rígida horizontal, hipótese demonstrativa',min_margin_mm=0)
def tech_args():
 a=args();b=brief('DEMO-STATIC','B');return dict(**a,brief=b,transfers=[{'from':'TOP','to':'BASE','basis':'contato horizontal'}],beam_checks=[],risks=[])
class Tests(unittest.TestCase):
 def test_mass(self):
  p=fixture();r=estimate_mass(p,densities(p));self.assertAlmostEqual(r['mass_kg'],.21);self.assertAlmostEqual(r['center_mm'][2],(0.06*5+.15*60)/.21);self.assertEqual(r['assumed_density_parts'],['BASE','TOP'])
 def test_density_missing(self):self.assertRaises(ValueError,estimate_mass,fixture(),{'BASE':density()})
 def test_density_invalid(self):
  p=fixture();d=densities(p);d['BASE']['kg_m3']=-1;self.assertRaises(ValueError,estimate_mass,p,d)
 def test_self_weight(self):
  a=args();a['load_cases']=[self_case()];r=screen_stability(**a);self.assertAlmostEqual(r['cases'][0]['min_margin_mm'],50);self.assertTrue(r['all_cases_within_margin'])
 def test_tip(self):
  r=screen_stability(**args());self.assertAlmostEqual(r['cases'][1]['center_of_pressure_mm'][0],50+100/(.21*G));self.assertTrue(r['cases'][1]['within_requested_margin']);a=args();a['load_cases']=[push(2)];self.assertFalse(screen_stability(**a)['all_cases_within_margin'])
 def test_requested_margin(self):
  a=args();a['min_margin_mm']=10;self.assertFalse(screen_stability(**a)['all_cases_within_margin'])
 def test_vertical_load(self):
  a=args();c=push();c['forces'][0]['force_N']=[0,0,-10];a['load_cases']=[c];r=screen_stability(**a);self.assertAlmostEqual(r['cases'][0]['center_of_pressure_mm'][0],(.21*G*50+10*75)/(.21*G+10));self.assertFalse(r['cases'][0]['sliding_not_checked'])
 def test_support_mismatch(self):
  a=args();a['supports']=['TOP'];self.assertRaises(ValueError,screen_stability,**a)
 def test_point_off_solid(self):
  a=args();a['load_cases'][1]['forces'][0]['point_mm']=[200,0,100];self.assertRaises(ValueError,screen_stability,**a)
 def test_uplift(self):
  a=args();a['load_cases'][1]['forces'][0]['force_N']=[0,0,1];self.assertRaises(ValueError,screen_stability,**a)
 def test_path(self):
  p=fixture();r=path_data(p,geometry(p),['BASE'],[dict(**{'from':'TOP','to':'BASE'},basis='simulação')]);self.assertTrue(r['all_parts_reach_support']);self.assertAlmostEqual(r['transfers'][0]['area_mm2'],2500)
 def test_reverse_path(self):
  p=fixture();self.assertRaises(ValueError,path_data,p,geometry(p),['BASE'],[dict(**{'from':'BASE','to':'TOP'},basis='simulação')])
 def test_missing_path(self):
  p=fixture();self.assertEqual(path_data(p,geometry(p),['BASE'],[])['parts_without_path'],['TOP'])
 def beam(self,p=None):
  p=p or create_project('BEAM',parts=[panel('P',400,100,20,[0,0,0])]);return dict(project=p,part='P',span_axis='x',modulus_MPa=8000,allowable_MPa=8,deflection_limit_mm=1,center_load_N=100,uniform_load_N=0,material_basis='parâmetros hipotéticos',support_basis='apoios ideais nas pontas',load_basis='carga de demonstração',density=density())
 def test_beam(self):
  a=self.beam();r=beam_screen(**a);w=.4*.1*.02*600*G;self.assertAlmostEqual(r['stress_MPa'],(100*400/4+w*400/8)/(100*20**2/6));self.assertAlmostEqual(r['deflection_mm'],100*400**3/(48*8000*(100*20**3/12))+5*w*400**3/(384*8000*(100*20**3/12)))
 def test_beam_overload(self):
  a=self.beam();a['center_load_N']=2000;self.assertFalse(beam_screen(**a)['within_limits'])
 def test_beam_short(self):
  a=self.beam(create_project('B',parts=[panel('P',100,100,20,[0,0,0])]));self.assertRaises(ValueError,beam_screen,**a)
 def test_beam_cutout(self):
  p=panel('P',400,100,20,[0,0,0]);p['holes']=[[100,50,10]];self.assertRaises(ValueError,beam_screen,**self.beam(create_project('B',parts=[p])))
 def opening_case(self):
  p=panel('P',200,200,10,[0,0,0]);p['cutouts']=[[[20,20],[120,20],[120,170],[20,170]]];return create_project('OPEN',parts=[p])
 def test_opening_default(self):
  r=review_safety_geometry(brief('OPEN'),self.opening_case(),[]);self.assertEqual(r['openings'][0]['dimensions_mm'],[100,150]);self.assertEqual(r['openings'][0]['benchmark'],'not_applied');self.assertIn('entrapment',r['required_risks']);self.assertFalse(r['fabrication_released'])
 def test_opening_benchmark(self):
  r=review_safety_geometry(brief('OPEN'),self.opening_case(),[],True,'benchmark comparativo explícito, não certificação');self.assertEqual(r['openings'][0]['benchmark'],'potential_range');self.assertTrue(r['pending'])
 def test_opening_needs_basis(self):self.assertRaises(ValueError,review_safety_geometry,brief('OPEN'),self.opening_case(),[],True)
 def test_risk_class(self):
  p=fixture();b=brief('DEMO-STATIC','C');r=review_safety_geometry(b,p,[]);self.assertTrue({'human_load','fall','access_exit','tipping_sliding'}<=set(r['required_risks']))
 def test_false_na(self):
  r=review_safety_geometry(brief('OPEN'),self.opening_case(),[dict(id='entrapment',parts=['P'],scenario='abertura',control='inspecionar',verification='não realizado',status='not_applicable',basis='teste')]);self.assertTrue(any('N/A' in x for x in r['pending']))
 def test_composite(self):
  a=tech_args();r=review_technical(**a);self.assertEqual(r['maturity']['maturity'],'M2');self.assertTrue(r['load_paths']['all_parts_reach_support']);self.assertFalse(r['technical_verification_complete']);self.assertFalse(r['fabrication_released']);self.assertTrue(r['blockers']);self.assertEqual(r['project_sha256'],digest(a['project']))
 def test_opposing_horizontal(self):
  a=args();c=push();c['forces'].append(dict(part='TOP',point_mm=[25,50,100],force_N=[-1,0,0],basis='oposta'));a['load_cases']=[c];r=screen_stability(**a);self.assertTrue(r['cases'][0]['sliding_not_checked']);self.assertAlmostEqual(r['cases'][0]['center_of_pressure_mm'][0],50)
 def test_brief_envelope(self):
  a=tech_args();a['brief']['fields']['dimensions_mm']['value']=[10,10,10];self.assertRaises(ValueError,review_technical,**a)
 def test_technical_gate_requires_construction(self):
  from workflow import run_workflow
  a=tech_args();req=dict(operation='export_fabrication_book',arguments=dict(project=a['project']))
  with tempfile.TemporaryDirectory() as tmp:
   r=run_workflow(a['brief'],req,tmp,timeout=60,require_technical_screen=True);self.assertEqual(r['status'],'blocked_construction');self.assertFalse(any(c['operation']=='export_fabrication_book' for c in r['calls']))
 def test_dispatch(self):
  p=fixture();self.assertAlmostEqual(dispatch(dict(operation='estimate_mass',arguments=dict(project=p,densities=densities(p))),'.')['mass_kg'],.21)
 def test_workflow(self):
  from workflow import run_workflow
  a=tech_args();req=dict(operation='review_technical',arguments=a)
  with tempfile.TemporaryDirectory() as tmp:
   r=run_workflow(a['brief'],req,tmp,timeout=60);self.assertEqual(r['status'],'requires_technical_revision');self.assertTrue(r['calls'][-1]['ok']);self.assertFalse(r['fabrication_released'])
if __name__=='__main__':unittest.main(verbosity=2)
