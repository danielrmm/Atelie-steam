import copy
import tempfile
import unittest
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from corrective_demo import fixture, proposed_construction, CONTEXT, book_inputs
from corrective_cycle import review_corrective_cycle, evidence_context
from project_cli import create_project, modify_project, dispatch
from pdf_layout import renumber_pages


@lru_cache(maxsize=1)
def _pair():
    b,parts,t,c=fixture()
    p=create_project(b['project_id'],parts=parts)
    parts=copy.deepcopy(parts);parts[-1]['origin'][2]=76
    q=modify_project(p,1,{'parts':parts})
    t2=copy.deepcopy(t)
    t2['transfers'] += [dict(**{'from':'TOP','to':pid},basis='Teste de contato nominal.') for pid in ('L','R')]
    c2=proposed_construction(q,c)
    return b,dict(project=p,construction=c,technical=t),dict(project=q,construction=c2,technical=t2)


def pair():return copy.deepcopy(_pair())


class Tests(unittest.TestCase):
    def test_native_correction(self):
        b,p,q=pair();r=review_corrective_cycle(b,p,q,CONTEXT)
        paths=next(x for x in r['checks'] if x['id']=='compression_paths')
        self.assertEqual(paths['before_pending'],['TOP']);self.assertEqual(paths['after_pending'],[])
        self.assertEqual(paths['state'],'computationally_resolved')
        decisions=next(x for x in r['checks'] if x['id']=='connection_decisions')
        self.assertEqual(len(decisions['before_pending']),2);self.assertEqual(decisions['after_pending'],[])
        self.assertEqual(r['after']['construction']['contact_count'],4)
        self.assertEqual(r['after']['construction']['maturity'],'M2')
        self.assertTrue(r['blockers']);self.assertFalse(r['corrective_cycle_complete'])
        self.assertFalse(r['fabrication_released']);self.assertEqual(r['evidence_context']['kind'],'synthetic')
        self.assertEqual(r['geometry_changes'],[dict(part='TOP',field='origin',before=[0,0,77],after=[0,0,76])])
    def test_reject_skipped_revision(self):
        b,p,q=pair();q['project']['revision']=3
        self.assertRaises(ValueError,review_corrective_cycle,b,p,q,CONTEXT)
    def test_reject_other_project(self):
        b,p,q=pair();q['project']['project_id']='OTHER'
        self.assertRaises(ValueError,review_corrective_cycle,b,p,q,CONTEXT)
    def test_cannot_remove_load(self):
        b,p,q=pair();q['technical']['load_cases'].pop()
        self.assertRaisesRegex(ValueError,'load_cases',review_corrective_cycle,b,p,q,CONTEXT)
    def test_cannot_change_force(self):
        b,p,q=pair();q['technical']['load_cases'][1]['forces'][0]['force_N']=[0,-.1,0]
        self.assertRaisesRegex(ValueError,'load_cases',review_corrective_cycle,b,p,q,CONTEXT)
    def test_cannot_change_density(self):
        b,p,q=pair();q['technical']['densities']['BASE']['kg_m3']=1000
        self.assertRaisesRegex(ValueError,'densities',review_corrective_cycle,b,p,q,CONTEXT)
    def test_cannot_reduce_margin(self):
        b,p,q=pair();p['technical']['min_margin_mm']=10
        self.assertRaisesRegex(ValueError,'margem',review_corrective_cycle,b,p,q,CONTEXT)
    def test_context(self):
        self.assertEqual(evidence_context()['kind'],'unspecified')
        self.assertRaises(ValueError,evidence_context,{'kind':'synthetic','basis':''})
    def test_real_entry_does_not_create_confirmation(self):
        from workflow import run_workflow
        b,p,q=pair();b['class_choice']['confirmed_by_user']=False
        with tempfile.TemporaryDirectory() as tmp,patch('workflow.probe') as native:
            r=run_workflow(b,dict(operation='review_corrective_cycle',arguments=dict(brief=b,previous=p,current=q,context=CONTEXT)),tmp)
            self.assertEqual(r['status'],'blocked_requirements');native.assert_not_called()
    def test_footer_geometry_and_order(self):
        # The new full-width cover must precede the sole new number at the end.
        old=BytesIO();c=canvas.Canvas(old,pagesize=(800,600));c.drawString(720,24,'99999');c.save();old.seek(0)
        w=PdfWriter();w.append(PdfReader(old));renumber_pages(w,dict(project_id='QA',revision=2))
        data=w.pages[0].get_contents().get_data()
        self.assertIn(b'0 0 800 37 re',data);self.assertLess(data.rfind(b'99999'),data.rfind(b'0 0 800 37 re'))
        self.assertEqual(float(w.pages[0].mediabox.width),800)
    def test_practical_plan_has_all_stages(self):
        from builder_documents import review_execution_plan
        b,p,q=pair();book,plan=book_inputs(q['project'],q['construction']);r=review_execution_plan(book['stages'],plan)
        self.assertEqual(r['missing_execution_stages'],[]);self.assertIsNone(r['minutes_known'])
        self.assertIsNone(r['priced_subtotal_brl']);self.assertEqual(len(book['records']),4)
        self.assertFalse(any('criança' in x for x in r['limitations']))
    def test_context_audit_cannot_drop_synthetic_label(self):
        import json
        from test_validation_cases import Acceptance
        from builder_documents import audit_builder_documents,sha
        with tempfile.TemporaryDirectory() as tmp,patch('fabrication_book.audit_fabrication_book',return_value={'document_integrity':True}):
            p,r=Acceptance().audit_fixture(tmp);d=Path(tmp)
            inp=json.loads((d/'99-dados/entradas.json').read_text());inp['evidence_context']=CONTEXT
            (d/'99-dados/entradas.json').write_text(json.dumps(inp));r['evidence_context']=CONTEXT
            (d/'99-dados/revisao.json').write_text(json.dumps({'evidence_context':CONTEXT}))
            for name in ('99-dados/entradas.json','99-dados/revisao.json'):r['files'][name]=sha(d/name)
            (d/'manifesto.json').write_text(json.dumps(r));self.assertTrue(audit_builder_documents(p,d)['document_integrity'])
            r.pop('evidence_context');(d/'manifesto.json').write_text(json.dumps(r))
            self.assertFalse(audit_builder_documents(p,d)['checks']['evidence_context'])
    def test_context_audit_cannot_orphan_cycle_report(self):
        import json
        from test_validation_cases import Acceptance
        from builder_documents import audit_builder_documents,sha
        with tempfile.TemporaryDirectory() as tmp,patch('fabrication_book.audit_fabrication_book',return_value={'document_integrity':True}):
            p,r=Acceptance().audit_fixture(tmp);d=Path(tmp)
            (d/'99-dados/revisao.json').write_text(json.dumps({'corrective_cycle':{'revision':1}}))
            r['files']['99-dados/revisao.json']=sha(d/'99-dados/revisao.json')
            (d/'manifesto.json').write_text(json.dumps(r))
            self.assertFalse(audit_builder_documents(p,d)['checks']['corrective_cycle'])
    def test_audit_recomputes_results_even_if_hashes_are_updated(self):
        import json
        from test_validation_cases import Acceptance
        from builder_documents import audit_builder_documents,sha
        from connections import fingerprint
        b,old,new=pair();p=new['project'];cycle=review_corrective_cycle(b,old,new,CONTEXT)
        with tempfile.TemporaryDirectory() as tmp,patch('fabrication_book.audit_fabrication_book',return_value={'document_integrity':True}):
            _,r=Acceptance().audit_fixture(tmp);d=Path(tmp)
            inp=json.loads((d/'99-dados/entradas.json').read_text());inp.update(project=p,brief=b,corrective_previous=old,construction=new['construction'],technical=new['technical'],evidence_context=CONTEXT)
            rev=dict(evidence_context=CONTEXT,corrective_cycle=cycle)
            tpl=json.loads((d/'moldes/moldes.json').read_text());tpl['project_sha256']=fingerprint(p)
            r.update(project_id=p['project_id'],revision=p['revision'],project_sha256=fingerprint(p),evidence_context=CONTEXT)
            for name,value in [('99-dados/entradas.json',inp),('99-dados/revisao.json',rev),('moldes/moldes.json',tpl)]:
                (d/name).write_text(json.dumps(value));r['files'][name]=sha(d/name)
            (d/'manifesto.json').write_text(json.dumps(r));self.assertTrue(audit_builder_documents(p,d)['document_integrity'])
            rev['corrective_cycle']['checks'][0]['after_pending']=['TOP']
            rev['corrective_cycle']['after']['technical']['load_paths']['parts_without_path']=['TOP']
            (d/'99-dados/revisao.json').write_text(json.dumps(rev));r['files']['99-dados/revisao.json']=sha(d/'99-dados/revisao.json')
            (d/'manifesto.json').write_text(json.dumps(r));self.assertFalse(audit_builder_documents(p,d)['checks']['corrective_cycle'])
    def test_installed_package_executes_native_preflight(self):
        import importlib.util,json,subprocess,sys,zipfile
        root=Path(__file__).resolve().parents[1]
        spec=importlib.util.spec_from_file_location('build_plugin',root/'tools/build_plugin.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp);result=mod.build(root/'plugin',tmp/'plugin.zip','0.9.1-e.1')
            with zipfile.ZipFile(result['archive']) as z:z.extractall(tmp/'installed')
            path=tmp/'installed/skills/parametric-cad/engine/adapters'
            code='import sys,json;sys.path.insert(0,'+repr(str(path))+');from environment_check import probe;print(json.dumps(probe("cad",30)))'
            p=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,timeout=90)
            self.assertEqual(p.returncode,0,p.stderr);r=json.loads(p.stdout);self.assertTrue(r['native_available'],r)
            self.assertTrue(all(x['ok'] for x in r['calls']))
    def test_package_has_claude_manifest(self):
        import importlib.util,json,zipfile
        root=Path(__file__).resolve().parents[1]
        spec=importlib.util.spec_from_file_location('build_plugin',root/'tools/build_plugin.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        source=json.loads((root/'plugin/plugin.json').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp);result=mod.build(root/'plugin',tmp/'plugin.zip','9.9.9-teste')
            with zipfile.ZipFile(result['archive']) as z:
                names=z.namelist();claude=json.loads(z.read('.claude-plugin/plugin.json'))
            self.assertEqual(claude['name'],source['name']);self.assertEqual(claude['version'],'9.9.9-teste')
            self.assertFalse(any(n.startswith('bin/') for n in names))
            self.assertIn('plugin.json',names);self.assertIn('.codex-plugin/plugin.json',names)
            # base sem manifesto Claude recebe o canônico
            base=tmp/'base';import shutil;shutil.copytree(root/'plugin',base);shutil.rmtree(base/'.claude-plugin')
            result=mod.build(base,tmp/'semclaude.zip','9.9.9-teste')
            with zipfile.ZipFile(result['archive']) as z:self.assertEqual(json.loads(z.read('.claude-plugin/plugin.json'))['name'],'atelie-steam')


if __name__=='__main__':unittest.main(verbosity=2)
