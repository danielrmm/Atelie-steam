import unittest, tempfile, copy, xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
from project_cli import create_project, dispatch

class RenderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.p=create_project('PREVIEW',parameters={})
    def test_render_house(self):
        p=copy.deepcopy(self.p)
        with tempfile.TemporaryDirectory() as tmp:
            r=dispatch(dict(operation='render_model',arguments={'project':p}),tmp)
            self.assertEqual(r['parts'],7);self.assertEqual(len(r['files']),9)
            dest=Path(r['directory'])
            for name in ('perspectiva','frente','superior','explodido'):
                self.assertGreater(len(ET.parse(dest/f'{name}.svg').findall('.//{http://www.w3.org/2000/svg}path')),0)
                with Image.open(dest/f'{name}.png') as im:
                    self.assertEqual(im.size,(920,540));self.assertGreater(len(im.getcolors(1000000)),1)
            with Image.open(dest/'prancha.png') as im:self.assertEqual(im.size,(1920,1370))
            self.assertEqual(p,self.p)
            with self.assertRaises(FileExistsError):dispatch(dict(operation='render_model',arguments={'project':p}),tmp)
    def test_freeform(self):
        p=create_project('ONE',parts=[self.p['parts'][0]])
        with tempfile.TemporaryDirectory() as tmp:
            r=dispatch(dict(operation='render_model',arguments={'project':p}),tmp)
            self.assertEqual(r['parts'],1); self.assertEqual(r['bounds_mm'],[450,400,15])
    def test_invalid_project(self):
        p=copy.deepcopy(self.p);p['parameters']['w']=10
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):dispatch(dict(operation='render_model',arguments={'project':p}),tmp)
            self.assertFalse(list(Path(tmp).iterdir()))
if __name__=='__main__':unittest.main(verbosity=2)
