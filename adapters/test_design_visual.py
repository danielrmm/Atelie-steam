import unittest,copy,tempfile,importlib.util
from pathlib import Path
from concept_design import review_concepts,link_concept
from project_cli import create_project,dispatch,modify_project
from render_solid import meshes,export_glb,render_solid
from connections import fingerprint
from PIL import Image
import numpy as np

def demo():
    b=dict(function='caixa',constraints=['madeira'],identity=['abertura'],pending=['fixação'])
    def c(i):return dict(id=i,name=i,form=i,layout=i,features=['abertura'],fabrication=['corte'],risks=['fixação'],tradeoff='teste')
    return b,[c('A'),c('B')]
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        h=create_project('HOUSE',parameters={});cls.p=create_project('ONE',parts=[h['parts'][0]])
    def test_concept(self):
        b,c=demo();self.assertEqual(review_concepts(b,c,'A')['selected'],'A')
    def test_repeat(self):
        b,c=demo();c[1]['form']='A';c[1]['layout']='A'
        with self.assertRaises(ValueError):review_concepts(b,c)
    def test_one(self):
        b,c=demo()
        with self.assertRaises(ValueError):review_concepts(b,c[:1])
    def test_selection(self):
        b,c=demo()
        with self.assertRaises(ValueError):review_concepts(b,c,'C')
    def test_link(self):
        b,c=demo();r=review_concepts(b,c,'A');f=[dict(feature='abertura',parts=['P01'],status='modeled',reason='teste')];s=link_concept(self.p,r,f);self.assertEqual(s['project_sha256'],fingerprint(self.p));q=modify_project(self.p,1,{'parts':self.p['parts']});self.assertNotEqual(s['project_sha256'],fingerprint(q))
    def test_missing(self):
        b,c=demo()
        with self.assertRaises(ValueError):link_concept(self.p,review_concepts(b,c,'A'),[])
    def test_wrong_part(self):
        b,c=demo();r=review_concepts(b,c,'A')
        with self.assertRaises(ValueError):link_concept(self.p,r,[dict(feature='abertura',parts=['BAD'],status='modeled',reason='teste')])
    def test_mesh(self):
        m=meshes(self.p)[0];self.assertEqual(m['id'],'P01');np.testing.assert_allclose(np.ptp(m['vertices'],axis=0),[450,400,15])
    def test_tolerance(self):
        with self.assertRaises(ValueError):meshes(self.p,0)
    def test_glb(self):
        with tempfile.TemporaryDirectory() as t:
            r=export_glb(meshes(self.p),Path(t)/'m.glb');self.assertEqual(r['nodes'],1);self.assertTrue(r['bounds_verified'])
    def test_bad_explosion(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError):render_solid(self.p,t,explosion={'BAD':[0,0,1]})
            self.assertEqual(list(Path(t).iterdir()),[])
    @unittest.skipUnless(importlib.util.find_spec('vtk'),'VTK opcional ausente')
    def test_solid(self):
        p=copy.deepcopy(self.p)
        with tempfile.TemporaryDirectory() as t:
            r=dispatch(dict(operation='render_solid',arguments={'project':p,'explosion':{'P01':[0,0,25]},'highlight':['P01']}),t);self.assertEqual(r['parts'],1);self.assertEqual(r['project_sha256'],fingerprint(p));self.assertEqual(p,self.p)
            for n in ('principal','traseira','lateral','explodido','detalhe','componentes'):
                with Image.open(Path(r['directory'])/(n+'.png')) as im:self.assertGreater(len(im.getcolors(2000000)),1)
            with self.assertRaises(FileExistsError):render_solid(p,t)
if __name__=='__main__':unittest.main(verbosity=2)
