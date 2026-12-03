import unittest,copy,tempfile,importlib.util,json
from pathlib import Path
from PIL import Image
from project_cli import create_project,check,dispatch
from paineis_livres import panel
from connections import fingerprint
from visual_guide import palette,offsets_for,part_sheets,joint_section,export_visual_guide
from render_solid import meshes

def rect(w,h):return [(0,0),(w,0),(w,h),(0,h)]
def sample():
    return create_project('TEST-VISUAL',parts=[panel('A','Base',rect(80,60),9,blank=[80,60,9]),panel('B','Parede',rect(60,50),9,(0,0,9),(0,1,0),(1,0,0),blank=[60,50,9]),panel('C','Reforço',rect(12,12),60,(9,60,9),(1,0,0),(0,-1,0),blank=[60,12,12])])
def joint():return dict(parts=['A','B','C'],plane=dict(origin=[0,30,0],u=[1,0,0],normal=[0,-1,0]),region=[0,0,40,40],glue_pairs=[['A','C'],['B','C']],detail_depth=30,detail_offsets={'B':[-15,0,15],'C':[18,0,18]})
class Tests(unittest.TestCase):
    def setUp(self):self.p=sample()
    def test_palette(self):
        r=palette(self.p,{'A':{'color':'#123456','finish':'paint'}});self.assertEqual(r['A']['finish'],'paint');self.assertEqual(set(r),{'A','B','C'})
    def test_bad_palette(self):
        for x in [{'X':{'color':'#123456','finish':'wood'}},{'A':{'color':'bad','finish':'wood'}},{'A':{'color':'#123456','finish':'fake'}}]:
            with self.assertRaises(ValueError):palette(self.p,x)
    def test_offsets(self):
        for x in [{'BAD':[1,2,3]},{'A':[1,2]},{'A':[float('nan'),0,0]}]:
            with self.assertRaises(ValueError):offsets_for(meshes(self.p),x)
    def test_section(self):
        with tempfile.TemporaryDirectory() as t:
            r=joint_section(self.p,check(self.p),joint(),Path(t)/'section.png');self.assertEqual(r['glue_length_mm_approx'],[12.,12.]);self.assertEqual(r['parts'][2]['bounds_uv_mm'],[9.,9.,21.,21.])
    def test_missing_section(self):
        j=joint();j['plane']['origin']=[0,90,0]
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError):joint_section(self.p,check(self.p),j,Path(t)/'s.png')
    def test_wrong_glue(self):
        j=joint();j['region']=[9.1,9.1,30,30]
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError):joint_section(self.p,check(self.p),j,Path(t)/'s.png')
    def test_bad_axes(self):
        j=joint();j['plane']['normal']=[1,0,0]
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError):joint_section(self.p,check(self.p),j,Path(t)/'s.png')
    def test_profile_hole(self):
        p=create_project('HOLE',parts=[panel('A','Painel',rect(100,60),9,holes=[(30,30,5)],cutouts=[[(60,20),(80,20),(80,40),(60,40)]])]);
        with tempfile.TemporaryDirectory() as t:
            r=part_sheets(p,p['parts'][0],t);self.assertEqual((r['profile_vertices'],r['cutout_vertices'],r['holes']),(4,4,1));self.assertEqual(len(r['files']),2)
    def test_longitudinal(self):
        with tempfile.TemporaryDirectory() as t:
            r=part_sheets(self.p,self.p['parts'][2],t);self.assertEqual(r['extrusion_mm'],60)
    def test_bad_ids(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError):export_visual_guide(self.p,t,part_ids=['BAD'])
            self.assertEqual(list(Path(t).iterdir()),[])
    @unittest.skipUnless(importlib.util.find_spec('vtk'),'VTK opcional ausente')
    def test_full(self):
        p=copy.deepcopy(self.p);before=fingerprint(p)
        with tempfile.TemporaryDirectory() as t:
            r=dispatch(dict(operation='export_visual_guide',arguments={'project':p,'explosion':{'A':[0,0,-30],'B':[-30,0,0],'C':[30,0,35]},'joint':joint()}),t);self.assertEqual(r['project_sha256'],before);self.assertEqual(p,self.p);self.assertEqual(len(r['sheets']),3);self.assertEqual(r['explosion']['visible'],['A','B','C']);self.assertEqual(r['section']['glue_length_mm_approx'],[12.,12.]);self.assertTrue('detalhe-uniao.png' in r['files'])
            for n in r['files']:
                if n.endswith('.png'):
                    with Image.open(Path(r['directory'])/n) as im:self.assertGreater(len(im.getcolors(2500000)),1)
            with self.assertRaises(FileExistsError):export_visual_guide(p,t)
if __name__=='__main__':unittest.main(verbosity=2)
