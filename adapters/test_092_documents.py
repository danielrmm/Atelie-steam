import copy
import json
import tempfile
import unittest
from pathlib import Path
from pypdf import PdfReader
from test_builder_documents import demo
from test_project_continuity import registry, walking_brief
from builder_documents import export_builder_documents, audit_builder_documents, review_execution_plan
from print_templates import export_print_templates
from structural_checks import review_use_cases


def child_task():
    return dict(task='measure',age_basis='Habilidade avaliada pelo adulto no cenário sintético',supervision='Adulto acompanha junto à bancada baixa',material_basis='Peça leve, apoiada e sem farpas',risk='Prender dedo na trena ou deslocar a peça',control='Adulto estabiliza a peça e controla recolhimento da fita',check='Interromper se a criança não controlar o gesto')


class Documents092(unittest.TestCase):
    def test_child_manual_task_with_context(self):
        s=dict(stage=1,minutes=None,basis='Proposta de atividade',adult='Conferir a peça antes de medir',child=child_task())
        result=review_execution_plan([{}],dict(steps=[s]),True)
        self.assertEqual(result['steps'][0]['child']['task'],'measure')

    def test_child_task_missing_material_context_rejected(self):
        s=dict(stage=1,minutes=None,basis='teste',adult='Conferir',child=child_task());del s['child']['material_basis']
        with self.assertRaises(ValueError):review_execution_plan([{}],dict(steps=[s]),True)

    def test_power_tool_task_rejected(self):
        c=child_task();c['task']='power_drill'
        with self.assertRaises(ValueError):review_execution_plan([{}],dict(steps=[dict(stage=1,minutes=None,basis='teste',adult='Preparar',child=c)]),True)

    def test_mobile_scenarios_not_replaced_by_static_pass(self):
        result=review_use_cases(walking_brief())
        self.assertEqual(len(result['required']),5);self.assertFalse(result['all_required_recorded']);self.assertTrue(result['pending'])
        cases=[dict(id=x,method='Avaliação externa a definir',status='external_evidence',basis='Registro simulado de ensaio',verification='Conferir documento de ensaio') for x in result['required']]
        result=review_use_cases(walking_brief(),cases)
        self.assertTrue(result['all_required_recorded']);self.assertTrue(result['pending']);self.assertEqual(result['physical_verification'],'pending')

    def test_region_reduces_sheets_and_marks_crop(self):
        p,b,k=demo()
        with tempfile.TemporaryDirectory() as a,tempfile.TemporaryDirectory() as c:
            full=export_print_templates(p,a)
            crop=export_print_templates(p,c,regions={'P01':[240,110,310,200]})
            self.assertLess(crop['parts'][0]['pages'],full['parts'][0]['pages'])
            self.assertEqual(crop['parts'][0]['region_mm'],[240,110,310,200])
            text=PdfReader(Path(crop['directory'])/'P01.pdf').pages[0].extract_text();self.assertIn('RECORTE',text)

    def test_region_outside_profile_rejected(self):
        p,b,k=demo()
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):export_print_templates(p,d,regions={'P01':[250,110,320,200]})

    def test_documents_include_source_package_and_primary_use(self):
        p,b,k=demo();r=registry(b)
        plan=dict(steps=[dict(stage=1,minutes=None,basis='Cenário simulado',adult='Conferir contorno e dimensões',child=child_task())])
        with tempfile.TemporaryDirectory() as d:
            result=export_builder_documents(p,b,k,d,requirements=r,execution_plan=plan,template_regions={'P01':[240,110,310,200]},evidence_context=dict(kind='synthetic',basis='Caso de teste, sem estoque medido'))
            out=Path(result['directory']);self.assertTrue(result['audit']['document_integrity'])
            self.assertEqual(result['requirements_sha256'],__import__('project_brief').digest(r))
            source=out/'retomada'/f"{p['project_id']}-R001-fonte";self.assertTrue((source/'requirements.json').is_file())
            text='\n'.join(x.extract_text() for x in PdfReader(out/'caderno-construtor.pdf').pages)
            self.assertIn('O que este projeto deve fazer',text);self.assertIn('Uso principal do cenário sintético',text);self.assertIn('proposta a confirmar',text)
            # Rehashing a modified region must not bypass coverage verification.
            tpl=out/'moldes/moldes.json';v=json.loads(tpl.read_text());v['parts'][0]['region_mm']=[0,0,60,60];tpl.write_text(json.dumps(v))
            from builder_documents import sha
            m=json.loads((out/'manifesto.json').read_text());m['files']['moldes/moldes.json']=sha(tpl);(out/'manifesto.json').write_text(json.dumps(m))
            self.assertFalse(audit_builder_documents(p,out)['checks']['templates'])


if __name__=='__main__':unittest.main()
