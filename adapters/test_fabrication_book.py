import copy,tempfile,unittest,importlib.util
from pathlib import Path
from project_cli import dispatch
from test_assembly_manual import sequence,records
from test_visual_guide import sample,joint
from fabrication_book import plan_materials,export_fabrication_book,audit_fabrication_book,_sidecars
from connections import fingerprint

def inputs():
    p=sample();inv={'schema_version':'1.0','revision':1,'units':'mm','stock':[dict(id='CH01',material='compensado',width=200,height=200,thickness=9,grain='none',status='usable',note='demonstrativo')],'tools':[]}
    a={x['id']:dict(material='pinus' if x['id']=='C' else 'compensado',grain='none',rotate=True) for x in p['parts']}
    l=dict(ids=['C'],material='pinus',stock=[dict(id='SAR01',section_mm=12,length_mm=200)],settings={})
    return p,dict(inventory=inv,assignments=a,stock_basis='hypothetical',linear=l)

class Tests(unittest.TestCase):
    def test_split(self):
        p,i=inputs();r=plan_materials(p,**i);self.assertEqual(r['sheet_scope'],['A','B']);self.assertEqual(r['linear_scope'],['C']);self.assertEqual(r['allocated'],['A','B','C']);self.assertEqual(r['project_sha256'],fingerprint(p));self.assertNotEqual(r['sheet_plan']['project_sha256'],r['project_sha256'])
    def test_insufficient(self):
        p,i=inputs();i['inventory']['stock']=[];i['linear']['stock']=[];r=plan_materials(p,**i);self.assertEqual(r['unplaced'],['A','B','C']);self.assertFalse(r['complete'])
    def test_duplicate(self):
        p,i=inputs();i['linear']['ids']=['C','C']
        with self.assertRaises(ValueError):plan_materials(p,**i)
    def test_wrong_linear(self):
        p,i=inputs();i['linear']['ids']=['A'];i['linear']['material']='compensado'
        with self.assertRaises(ValueError):plan_materials(p,**i)
    def test_material_mismatch(self):
        p,i=inputs();i['linear']['material']='compensado'
        with self.assertRaises(ValueError):plan_materials(p,**i)
    def test_unknown_assignment(self):
        p,i=inputs();i['assignments'].pop('A')
        with self.assertRaises(ValueError):plan_materials(p,**i)
    def test_basis(self):
        p,i=inputs();i['stock_basis']='invented'
        with self.assertRaises(ValueError):plan_materials(p,**i)
    def test_no_mutation(self):
        p,i=inputs();b=copy.deepcopy((p,i));plan_materials(p,**i);self.assertEqual((p,i),b)
    def test_no_linear(self):
        p,i=inputs();i['linear']=None;r=plan_materials(p,**i);self.assertEqual(r['sheet_scope'],['A','B','C']);self.assertEqual(r['unplaced'],['C'])
    @unittest.skipUnless(importlib.util.find_spec('vtk'),'VTK opcional ausente')
    def test_export_and_tamper(self):
        from pypdf import PdfReader
        p,i=inputs();original=copy.deepcopy(p)
        with tempfile.TemporaryDirectory() as t:
            r=dispatch(dict(operation='export_fabrication_book',arguments=dict(project=p,stages=sequence(),records=records(),details=[dict(stage=3,joint=joint())],**i)),t);d=Path(r['directory']);self.assertTrue(r['audit']['document_integrity']);self.assertFalse(r['fabrication_released']);self.assertEqual(p,original);self.assertEqual(r['allocated'],3);self.assertEqual(len(PdfReader(d/'caderno.pdf').pages),r['pages']);self.assertEqual(len(PdfReader(d/'caderno.pdf').outline),8)
            self.assertTrue(audit_fabrication_book(p,d)['document_integrity'])
            revised=copy.deepcopy(p);revised['revision']+=1;self.assertFalse(audit_fabrication_book(revised,d)['document_integrity'])
            with self.assertRaises(FileExistsError):export_fabrication_book(p,sequence(),root=t,records=records(),**i)
            (d/'materiais.csv').write_text('alterado');self.assertFalse(audit_fabrication_book(p,d)['document_integrity'])
            (d/'vistas/principal.png').unlink();self.assertFalse(audit_fabrication_book(p,d)['document_integrity'])
    def test_stale_concept(self):
        from concept_design import review_concepts,link_concept
        p,i=inputs();brief=dict(function='Apoio',constraints=['madeira'],identity=['simples'],pending=[]);c=[dict(id=k,name=k,form=k,layout=k,features=['apoio'],fabrication=['corte'],risks=['fixação'],tradeoff='avaliar') for k in ['A','B']];r=link_concept(p,review_concepts(brief,c,'A'),[dict(feature='apoio',parts=['A'],status='modeled',reason='base')]);_sidecars(p,None,r);r['revision']=0
        with self.assertRaises(ValueError):_sidecars(p,None,r)
if __name__=='__main__':unittest.main(verbosity=2)
