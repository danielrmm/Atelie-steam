import copy,json,tempfile,unittest,subprocess,sys
from pathlib import Path
from unittest.mock import patch
from project_brief import validate_brief,compare_revisions,readiness,digest
from environment_check import call_native,probe
from workflow import run_workflow

def brief(pid='DEMO-WORKFLOW',cls='A',confirmed=True):
    def f(value,status='confirmed',basis='Resposta simulada para teste, não dado real'):return dict(value=value,status=status,basis=basis)
    use=dict(occupiable=cls=='C',intended_climbing=False,human_load=cls=='C',child_use=True,ergonomic_fit=cls=='C',anchored=False)
    fields=dict(purpose=f('Amostra de madeira'),users=f(['criança acompanhada de adulto']),environment=f('interno'),tools=f(['serra','esquadro','grampos']),experience=f('beginner'),dimensions_mm=f([200,200,200]),use=f(use),support=f('mesa firme' if cls=='A' else 'piso plano'),location=f('Brasil'),budget=f(None,'pending','Orçamento ainda não informado'),deadline=f(None,'pending','Prazo não definido'))
    if cls in ('B','C'):fields.update(sheet=f(dict(material='compensado',format_mm=[2200,1600],thickness_mm=12,thickness_status='nominal_to_measure',source='formato comercial simulado para teste')))
    if cls=='C':fields.update(loads=f('Ocupação de uma criança; carga de projeto a dimensionar','assumption'),ergonomics=f('Dimensões ergonômicas simuladas confirmadas'))
    return dict(project_id=pid,class_choice=dict(value=cls,confirmed_by_user=confirmed,evidence='Confirmação simulada' if confirmed else ''),fields=fields)

def part():return dict(id='P01',name='Amostra',profile=[[0,0],[60,0],[60,40],[0,40]],thickness=9,origin=[0,0,0],u=[1,0,0],normal=[0,0,1],blank=[60,40,9])
def request(pid='DEMO-WORKFLOW'):return dict(operation='create_project',arguments=dict(project_id=pid,parts=[part()]))
class Tests(unittest.TestCase):
    def test_ambiguous(self):
        b=brief(confirmed=False);b['class_choice']['value']=None
        r=validate_brief(b);self.assertFalse(r['ready_for_detailed_model']);self.assertIn('classe não confirmada',r['issues'])
    def test_table(self):self.assertTrue(validate_brief(brief())['ready_for_detailed_model'])
    def test_ground(self):self.assertTrue(validate_brief(brief(cls='B'))['ready_for_detailed_model'])
    def test_occupied(self):self.assertTrue(validate_brief(brief(cls='C'))['ready_for_detailed_model'])
    def test_conflicting_class(self):
        b=brief(cls='B');b['fields']['use']['value']['occupiable']=True;self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_required_ergonomics(self):
        b=brief(cls='C');b['fields'].pop('ergonomics');self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_bench_load(self):
        b=brief(cls='B');b['fields']['use']['value']['human_load']=True;self.assertFalse(validate_brief(b)['ready_for_detailed_model']);b['fields']['loads']=dict(value='Casos de carga a dimensionar',status='assumption',basis='Hipótese de teste');self.assertTrue(validate_brief(b)['ready_for_detailed_model'])
    def test_assumed_dimensions(self):
        b=brief();b['fields']['dimensions_mm']['status']='assumption';self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_class_c_load_contradiction(self):
        b=brief(cls='C');b['fields']['use']['value']['human_load']=False;self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_assumed_tools(self):
        b=brief();b['fields']['tools']['status']='assumption';self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_dimension_invalid(self):
        b=brief();b['fields']['dimensions_mm']['value']=[True,20,30]
        with self.assertRaises(ValueError):validate_brief(b)
    def test_pending_optional(self):self.assertIn('budget',validate_brief(brief())['optional_pending'])
    def test_gate_without_native(self):
        with tempfile.TemporaryDirectory() as d,patch('workflow.probe') as p:
            r=run_workflow(brief(confirmed=False),request(),d);self.assertEqual(r['status'],'blocked_requirements');p.assert_not_called();self.assertTrue((Path(r['directory'])/'workflow-report.json').exists());self.assertTrue((Path(r['directory'])/'brief.json').exists())
    def test_environment_block(self):
        with tempfile.TemporaryDirectory() as d,patch('workflow.probe',return_value={'native_available':False}),patch('workflow.call_native') as p:
            r=run_workflow(brief(),request(),d);self.assertEqual(r['status'],'blocked_environment');self.assertIn('MODO DEGRADADO',r['degraded_label']);p.assert_not_called()
    def test_missing_cli(self):
        with tempfile.TemporaryDirectory() as d,patch('environment_check.CLI',Path(d)/'absent.py'):
            r=call_native(request(),d,'bad',10);self.assertFalse(r['ok']);self.assertNotEqual(r['returncode'],0);self.assertTrue((Path(d)/'bad-stderr.txt').exists())
    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.py';p.write_text('print("oops")');
            with patch('environment_check.CLI',p):self.assertFalse(call_native(request(),d,'bad')['ok'])
    def test_import_failure(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.py';p.write_text('import atelie_dependency_absent_for_test');
            with patch('environment_check.CLI',p):
                r=call_native(request(),d,'bad');self.assertFalse(r['ok']);self.assertIn('ModuleNotFoundError',r['stderr_tail'])
    def test_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'slow.py';p.write_text('import time;time.sleep(2)');
            with patch('environment_check.CLI',p):self.assertFalse(call_native(request(),d,'slow',.05)['ok'])
    def test_history(self):
        p=dict(project_id='X',revision=1,parts=[part()],parameters=None);q=copy.deepcopy(p);q['revision']=2;q['parts'][0]['name']='Alterado';r=compare_revisions(p,q);self.assertEqual(r['changed'],[{'id':'P01','fields':['name']}]);self.assertNotEqual(r['previous_sha256'],r['current_sha256'])
        with self.assertRaises(ValueError):compare_revisions(q,p)
    def test_stale_verification(self):
        p=dict(project_id='DEMO-WORKFLOW',revision=1,parts=[part()]);v=dict(project_sha256='stale',status='verificado_geometricamente',dimensions_mm=[60,40,9]);self.assertEqual(readiness(brief(),p,v)['maturity'],'M1');v['project_sha256']=digest(p);r=readiness(brief(),p,v,{'document_integrity':True});self.assertEqual(r['maturity'],'M2');self.assertFalse(r['fabrication_released'])
    def test_envelope(self):
        p=dict(project_id='DEMO-WORKFLOW',revision=1,parts=[part()]);v=dict(project_sha256=digest(p),status='verificado_geometricamente',dimensions_mm=[201,40,9]);self.assertFalse(readiness(brief(),p,v)['envelope_ok'])
    def test_native_cad(self):
        with tempfile.TemporaryDirectory() as d:
            r=run_workflow(brief(),request(),d);self.assertEqual(r['status'],'completed_preliminary');self.assertEqual(r['maturity']['maturity'],'M2');self.assertEqual(r['execution_mode'],'native');self.assertEqual(len(r['calls']),2);self.assertFalse(r['fabrication_released'])
    def test_cli_block(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'r.json';p.write_text(json.dumps(dict(operation='run_workflow',arguments=dict(brief=brief(confirmed=False),request=request()))));r=subprocess.run([sys.executable,str(Path(__file__).with_name('workflow.py')),str(p),'--output-root',d],capture_output=True,text=True);self.assertEqual(r.returncode,2);self.assertFalse(json.loads(r.stdout)['ok'])
if __name__=='__main__':unittest.main(verbosity=2)
