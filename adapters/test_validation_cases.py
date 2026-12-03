"""Fast acceptance checks and mutation tests of the document audit."""
import unittest, tempfile, json, copy
from pathlib import Path
from unittest.mock import patch
from validation_cases import fixture
from project_brief import validate_brief
from builder_documents import audit_builder_documents, review_execution_plan, sha
from reportlab.pdfgen import canvas
from connections import fingerprint

class Acceptance(unittest.TestCase):
    def test_classes(self):
        for name,cls in [('kombi','C'),('truck','A'),('bench','B'),('shelf','B')]:
            b,p,t,k=fixture(name);self.assertEqual(validate_brief(b)['class_choice'],cls);self.assertTrue(validate_brief(b)['ready_for_detailed_model']);self.assertEqual(set(x['id'] for x in p),set(x for s in k['stages'] for x in s['add']))
    def test_ambiguous(self):
        b,*_=fixture('kombi');b['class_choice']=dict(value=None,confirmed_by_user=False,evidence='');self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_bench_load(self):
        b,*_=fixture('bench');del b['fields']['loads'];self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_missing_execution(self):
        self.assertEqual(review_execution_plan([{},{}])['missing_execution_stages'],[1,2])
    def audit_fixture(self,d):
        b,parts,*_=fixture('truck');p=dict(project_id=b['project_id'],revision=1,parts=parts)
        d=Path(d);(d/'99-dados').mkdir();(d/'moldes').mkdir();(d/'caderno-integrado').mkdir()
        for name in ['caderno-construtor.pdf','anexo-tecnico.pdf','mapa-furacao.pdf','moldes/L.pdf']:
            c=canvas.Canvas(str(d/name));c.drawString(40,40,'teste');c.showPage();c.save()
        def save(name,x):(d/name).write_text(json.dumps(x))
        save('99-dados/entradas.json',dict(project=p,brief=b,template_ids=['L']));save('99-dados/revisao.json',{});save('caderno-integrado/manifesto.json',{});save('moldes/moldes.json',dict(project_sha256=fingerprint(p),parts=[dict(id='L',file='L.pdf',pages=1)],files={'L.pdf':sha(d/'moldes/L.pdf')}))
        r=dict(project_id=p['project_id'],revision=1,project_sha256=fingerprint(p),template_ids=['L'],template_pages=1,fabrication_released=False,pages={n:1 for n in ['caderno-construtor.pdf','anexo-tecnico.pdf','mapa-furacao.pdf']},files={x.relative_to(d).as_posix():sha(x) for x in d.rglob('*') if x.is_file()});save('manifesto.json',r);return p,r
    def mutate(self,change,key):
        with tempfile.TemporaryDirectory() as t,patch('fabrication_book.audit_fabrication_book',return_value={'document_integrity':True}):
            p,r=self.audit_fixture(t);d=Path(t);self.assertTrue(audit_builder_documents(p,d)['document_integrity']);change(d,r);(d/'manifesto.json').write_text(json.dumps(r));q=audit_builder_documents(p,d);self.assertFalse(q['document_integrity']);self.assertFalse(q['checks'][key])
    def test_missing_pdf_count(self):self.mutate(lambda d,r:r['pages'].pop('mapa-furacao.pdf'),'pdf_pages')
    def test_bad_total(self):self.mutate(lambda d,r:r.update(template_pages=2),'templates')
    def test_false_release(self):self.mutate(lambda d,r:r.update(fabrication_released=True),'inputs')
    def test_wrong_selected(self):
        def change(d,r):
            f=d/'99-dados/entradas.json';a=json.loads(f.read_text());a['template_ids']=['BASE'];f.write_text(json.dumps(a));r['files']['99-dados/entradas.json']=sha(f)
        self.mutate(change,'templates')
    def test_wrong_project(self):
        def change(d,r):
            f=d/'99-dados/entradas.json';a=json.loads(f.read_text());a['project']['revision']=2;f.write_text(json.dumps(a));r['files']['99-dados/entradas.json']=sha(f)
        self.mutate(change,'inputs')
if __name__=='__main__':unittest.main(verbosity=2)
