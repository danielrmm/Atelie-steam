import unittest, tempfile, copy, importlib.util
from pathlib import Path
from test_visual_guide import sample
from test_fabrication import project as flat_project, inv, board, assign
from fabrication import plan_cut
from project_cli import dispatch
from illustrated_manual import (review_illustrated_manual, export_illustrated_manual, expand_screws, check_screws, estimate_paint,
                                cut_sequence, ergonomics, render_scene)
VTK = importlib.util.find_spec('vtk') is not None
# sample(): A base 80×60×9 (z 0..9); B parede x 0..9, y 0..60, z 9..59; C reforço x 9..21, y 0..60, z 9..21

def spec():
    return dict(title='Teste', origins={'A': 'chapa 1', 'B': 'chapa 1', 'C': 'sarrafo 1'}, sizes={'A': '80 × 60', 'B': '60 × 50', 'C': '60'},
                pages_before=[dict(title='Compras', stores=[('LOJA', [('1 ×', 'Chapa 9 mm', 'R$ 10', False), ('1 ×', 'Lixa', '', True)])])],
                steps=[{'section': [1, 'Construir', 'Teste']},
                       dict(title='Base', group='MONTAR', add=['A'], views=[dict(labels=['A'], marks=[[1, [40, 30, 9]]], dims=[[[0, -10, 0], [80, -10, 0], '80']])],
                            items=[(1, 'Apoie a base.')], kid='Conferir a medida com a trena.', check='Base plana.'),
                       dict(title='Parede e reforço', group='MONTAR', add=['B', 'C'],
                            views=[dict(move={'B': [0, 0, 40], 'C': [0, 0, 40]}, arrows=[[[30, 30, 100], [30, 30, 60]]], glue=[dict(box=[0, 21, 0, 60, 9, 9.8])], marks=[[1, [10, 30, 9]]]),
                                   dict(screws=[dict(line={'from': [40, 4, 9], 'to': [40, 56, 9], 'spacing': 25, 'end_margin': 6}, dir=[0, 0, -1], length=8, diameter=3.5)], marks=[[2, [40, 30, 9]]])],
                            items=[(1, 'Cola na faixa amarela.'), (2, 'Parafuse de cima.')], kid='Passar a cola com pincel.', check='Parede a 90°.', legend=['nova', 'cola', 'parafuso'])])

class Tests(unittest.TestCase):
    def setUp(self): self.p = sample()
    def test_review_ok(self):
        r = review_illustrated_manual(self.p, spec()); self.assertTrue(r['ok']); self.assertEqual(r['steps'], 2)
    def test_missing_part(self):
        s = spec(); s['steps'][2]['add'] = ['B']; r = review_illustrated_manual(self.p, s); self.assertFalse(r['ok']); self.assertTrue(any('C' in x for x in r['problems']))
    def test_duplicate_part(self):
        s = spec(); s['steps'][2]['add'] = ['A', 'B', 'C']; self.assertFalse(review_illustrated_manual(self.p, s)['ok'])
    def test_numbers_must_match_marks(self):
        s = spec(); s['steps'][2]['items'] = [(1, 'x'), (3, 'y')]; r = review_illustrated_manual(self.p, s); self.assertTrue(any('números' in x for x in r['problems']))
    def test_kid_required(self):
        s = spec(); s['steps'][1]['kid'] = ''; self.assertFalse(review_illustrated_manual(self.p, s)['ok'])
    def test_origin_warning(self):
        s = spec(); del s['origins']['C']; r = review_illustrated_manual(self.p, s); self.assertTrue(r['ok']); self.assertTrue(any('C:' in w for w in r['warnings']))
    @unittest.skipUnless(VTK, 'VTK opcional ausente')
    def test_subassembly(self):
        from illustrated_manual import render_step_view
        with tempfile.TemporaryDirectory() as t:
            r = render_step_view(self.p, ['A', 'B', 'C'], ['C'], dict(subassembly=['B'], labels=['B', 'C']), Path(t)/'v.png'); self.assertEqual(set(r['anchors']), {'B', 'C'})
            with self.assertRaises(ValueError): render_step_view(self.p, ['A'], ['B'], dict(subassembly=['C']), Path(t)/'w.png')
    def test_screw_line(self):
        sc = expand_screws([dict(line={'from': [0, 0, 0], 'to': [300, 0, 0], 'spacing': 150, 'end_margin': 30}, dir=[0, 0, -1], length=30)])
        self.assertEqual(len(sc), 3); self.assertAlmostEqual(sc[0]['start'][0], 30); self.assertAlmostEqual(sc[-1]['start'][0], 270)
    def test_screw_tip(self):
        ok = expand_screws([dict(start=[40, 30, 9], dir=[0, 0, -1], length=8)]); bad = expand_screws([dict(start=[40, 30, 9], dir=[0, 0, -1], length=12)])
        self.assertEqual(check_screws(self.p, ok), []); self.assertIn('ponta', check_screws(self.p, bad)[0]['problem'])
    def test_paint(self):
        r = estimate_paint(self.p, {'A': dict(face_a='creme', face_b='creme', edges='coral')}, coverage_m2_per_l=10, coats={'creme': 1, 'coral': 2}, waste=0)
        c = {x['color']: x for x in r['colors']}; self.assertAlmostEqual(c['creme']['area_m2'], .0096, 4); self.assertAlmostEqual(c['coral']['area_m2'], .00252, 4)
        self.assertEqual(c['creme']['ml'], 1); self.assertEqual(c['creme']['can_ml'], 225)
    def test_paint_band(self):
        f = {'A': dict(face_a='menta', face_b='creme'), 'bands': [dict(part='A', face='face_a', polygon=[[0, 0], [80, 0], [80, 30], [0, 30]], color='coral')]}
        c = {x['color']: x['area_m2'] for x in estimate_paint(self.p, f)['colors']}; self.assertAlmostEqual(c['coral'], .0024, 5); self.assertAlmostEqual(c['menta'], .0024, 5)
    def test_cut_sequence(self):
        p = flat_project([(40, 30, 12), (40, 30, 12)]); plan = plan_cut(p, inv(board()), assign(p), margin=0)
        s = cut_sequence(plan); cuts = s['boards'][0]['cuts']; self.assertTrue(cuts); self.assertEqual([c['number'] for c in cuts], list(range(1, len(cuts)+1)))
        for c in cuts: self.assertEqual(len(c['segment_mm']), 2)
    def test_ergonomics(self):
        e = ergonomics(1200); self.assertEqual(e['approx_mm']['ajoelhada'], 870); self.assertFalse(e['normative'])
        with self.assertRaises(ValueError): ergonomics(100)
    @unittest.skipUnless(VTK, 'VTK opcional ausente')
    def test_export(self):
        before = copy.deepcopy(self.p)
        with tempfile.TemporaryDirectory() as t:
            r = dispatch(dict(operation='export_illustrated_manual', arguments=dict(project=self.p, spec=spec())), t)
            d = Path(r['directory']); self.assertEqual(self.p, before); self.assertTrue((d/'manual-ilustrado.pdf').read_bytes().startswith(b'%PDF'))
            self.assertEqual(r['steps'], 2); self.assertEqual(r['screws'], {'3,5 × 8': 3}); self.assertEqual(r['screw_issues'], []); self.assertTrue((d/'pecas'/'C.png').is_file())
            self.assertEqual(r['pages'], 4)
            with self.assertRaises(FileExistsError): export_illustrated_manual(self.p, spec(), t)
    @unittest.skipUnless(VTK, 'VTK opcional ausente')
    def test_exposed_screw_blocks(self):
        s = spec(); s['steps'][2]['views'][1]['screws'][0]['length'] = 14
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError): export_illustrated_manual(self.p, s, t)
            self.assertEqual([x for x in Path(t).iterdir() if x.is_dir() and 'manual' in x.name], [])
    @unittest.skipUnless(VTK, 'VTK opcional ausente')
    def test_scene(self):
        with tempfile.TemporaryDirectory() as t:
            r = render_scene(self.p, dict(stature_mm=1200, colors={'A': '#F5877A'}, people=[dict(pose='em_pe', x=-200, y=30, ground=0, heading=0)],
                                          dims=[[[-300, 30, 0], [-300, 30, 1200], '1200']]), Path(t)/'cena.png')
            self.assertTrue(Path(r['image']).is_file()); self.assertIn('D0', r['anchors']); self.assertEqual(r['ergonomics']['approx_mm']['altura_sentada'], 648)
            with self.assertRaises(ValueError): render_scene(self.p, dict(people=[dict(pose='voando', x=0, y=0)]), Path(t)/'x.png')
if __name__ == '__main__': unittest.main(verbosity=2)
