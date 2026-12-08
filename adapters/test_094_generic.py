"""0.9.4 — generalização: o motor e os documentos não podem depender do tipo de objeto.
Casos sintéticos variados: carrinho com rodas (tábuas, peças circulares, ponto de força no puxador),
caixa de tábuas cortada pela madeireira e guia passo a passo de um circuito (sem CAD)."""
import copy, json, shutil, tempfile, unittest
from pathlib import Path
from pypdf import PdfReader
from project_cli import create_project
from builder_layout import angles_in_project, curved_parts, tracing_rows, cut_method, cut_steps
from steam_trail import build_trail, features
from structural_checks import screen_stability
from project_brief import validate_brief
from step_guide import validate_guide, export_step_guide
from test_workflow import brief

ROOT = Path(__file__).resolve().parent.parent
HOUSE_WORDS = ('casa', 'boneca', 'telhado', 'frontão', 'quintal', 'pavimento', 'sobrado')


def cart():
    c = json.load(open(ROOT / 'examples/carrinho-rodas-sint.json', encoding='utf-8'))
    return create_project(c['project_id'], parts=c['parts'], components=c['components'])


def cart_brief(mode='ride_on'):
    b = brief('CARRINHO-SINT', 'B'); b['fields']['purpose']['value'] = 'Carrinho de puxar com rodas'
    b['fields']['dimensions_mm']['value'] = [500, 340, 300]
    b['fields']['use_profile'] = dict(value=dict(mode=mode, user_position='on_top' if mode == 'ride_on' else 'outside', weight_support='structure' if mode == 'ride_on' else 'none', floor=mode == 'ride_on', seat=False, secondary_modes=['puxado pelo adulto'], basis='teste sintético'), status='confirmed', basis='teste sintético')
    return b


class Geometry(unittest.TestCase):
    def test_wheels_are_curves_not_angles(self):
        p = cart()
        self.assertEqual(angles_in_project(p), [])
        self.assertEqual(sorted(curved_parts(p)), ['R01', 'R02', 'R03', 'R04'])

    def test_curved_tracing_points_to_template(self):
        p = cart(); r = tracing_rows(next(x for x in p['parts'] if x['id'] == 'R01'))
        self.assertTrue(r['curved'] if isinstance(r, dict) else any(x.get('curved') for x in r if isinstance(x, dict)))
        self.assertIn('molde 1:1', json.dumps(r, ensure_ascii=False))


class Trail(unittest.TestCase):
    def test_feature_driven_sessions(self):
        p = cart(); f = features(p, cart_brief())
        self.assertTrue(f['mobile']); self.assertEqual(len(f['wheel_like']), 4)
        t = build_trail(p, cart_brief()); titles = [s['title'] for s in t['sessions']]
        self.assertIn('Círculos e voltas', titles); self.assertIn('Força e movimento', titles)
        self.assertNotIn('Ângulos de verdade', titles)
        text = json.dumps(t, ensure_ascii=False).casefold()
        for w in HOUSE_WORDS: self.assertNotIn(w, text, w)

    def test_wheels_detected_without_use_profile(self):
        p = cart(); b = cart_brief(); del b['fields']['use_profile']
        self.assertTrue(features(p, b)['mobile'])


class Stability(unittest.TestCase):
    def test_force_point_at_handle(self):
        p = cart(); dens = {x['id']: dict(kg_m3=550, basis='hipótese de teste', status='assumption') for x in p['parts']}
        s = screen_stability(p, dens, ['R01', 'R02', 'R03', 'R04'], [dict(id='PP', kind='self_weight', basis='peso próprio', forces=[])],
                             'piso plano (teste)', 10, friction=dict(mu=0.3, basis='hipótese'),
                             force_points=[dict(label='puxador', height_mm=298, basis='altura do puxador no CAD')])
        st = s.get('stability', s)
        self.assertEqual(st['weakest_point'], 'puxador') if isinstance(st['weakest_point'], str) else self.assertIn('puxador', json.dumps(st['weakest_point'], ensure_ascii=False))
        self.assertTrue(any(r.get('point') == 'puxador' for r in st['critical_forces']))
        self.assertEqual(sorted(st['wheels']), ['R01', 'R02', 'R03', 'R04']); self.assertTrue(st['sliding']['applies_only_without_rolling'])
        self.assertTrue(any('rola' in l for l in st['limitations']))
        self.assertEqual(st['rolling_axes'], ['X']); self.assertIn(st['weakest_direction'], ('+Y', '-Y'))
        self.assertTrue(all(r['rolls_before_tipping'] == (r['direction'][1] == 'X') for r in st['critical_forces']))

    def test_force_points_validated(self):
        p = cart(); dens = {x['id']: dict(kg_m3=550, basis='h', status='assumption') for x in p['parts']}
        with self.assertRaises(ValueError):
            screen_stability(p, dens, ['R01', 'R02', 'R03', 'R04'], [], 'piso', 10, force_points=[dict(label='x')] * 7)


class Cutting(unittest.TestCase):
    def test_methods(self):
        self.assertEqual(cut_method([], 'supplier'), 'supplier')
        self.assertEqual(cut_method([], 'self'), 'supplier')
        self.assertEqual(cut_method([], 'self', ['serra']), 'serra')
        self.assertEqual(cut_method(['circular'], 'self'), 'circular')

    def test_supplier_steps(self):
        plan = dict(boards=[dict(id='T1', size_mm=[2000, 150], cuts=[dict(parent=[0, 0, 2000, 150], axis='x', at=400)])])
        steps = cut_steps(plan, method='supplier'); txt = json.dumps(steps, ensure_ascii=False)
        self.assertIn('madeireira', txt); self.assertIn('corte a 400 mm', txt); self.assertNotIn('Régua-guia', txt)


class Stock(unittest.TestCase):
    def test_board_stock_replaces_sheet(self):
        b = brief('CAIXA-SINT', 'B'); del b['fields']['sheet']
        b['fields']['stock'] = dict(value=[dict(kind='board', material='pinus', size_mm=[3000, 150], thickness_mm=20,
                                               thickness_status='nominal_to_measure', source='madeireira (teste)', cut_by='supplier')],
                                    status='confirmed', basis='teste sintético')
        r = validate_brief(b)
        self.assertFalse(any('stock' in i or 'sheet' in i for i in r['issues']), r['issues'])

    def test_bad_stock_kind(self):
        b = brief('CAIXA-SINT', 'B'); del b['fields']['sheet']
        b['fields']['stock'] = dict(value=[dict(kind='tijolo', material='x', size_mm=[100], thickness_mm=10, thickness_status='measured', source='t', cut_by='self')], status='confirmed', basis='t')
        with self.assertRaises(ValueError): validate_brief(b)


def circuit_guide():
    return dict(title='Lanterna de papelão com LED', summary='Um circuito simples com pilha, chave e LED dentro de uma caixa de papelão.',
                category='circuitos', difficulty='iniciante', time_range_min=dict(min=40, max=90, basis='estimativa sem teste'),
                supplies=[dict(item='LED 5 mm', kind='component', quantity=1), dict(item='Resistor 220 Ω', kind='component', quantity=1),
                          dict(item='Pilha 3 V CR2032 e suporte', kind='component', quantity=1), dict(item='Fita de cobre', kind='material'),
                          dict(item='Tesoura sem ponta', kind='tool')],
                safety=['Pilha tipo moeda é perigosa se engolida: o adulto guarda e instala.'],
                steps=[dict(title='Desenhar o caminho', text='Desenhe o trajeto da fita no papelão, do polo + ao LED e de volta ao polo −.',
                            check='Confira: o desenho fecha um circuito.', child_task='Desenhar o caminho com lápis.'),
                       dict(title='Colar a fita', text='Cole a fita de cobre sobre o desenho, sem cruzar os dois lados.',
                            check='Confira: as fitas + e − não se tocam.', child_task='Colar a fita sobre o desenho.'),
                       dict(title='Testar', text='O adulto instala a pilha; aperte a chave e veja o LED acender.', check='Confira: o LED acende.')],
                sources=[dict(title='Instructables — boas práticas', url='https://www.instructables.com')])


class Guide(unittest.TestCase):
    def test_rejects_adult_task_for_child(self):
        g = circuit_guide(); g['steps'][1]['child_task'] = 'Soldar o LED na fita.'
        with self.assertRaises(ValueError): validate_guide(g)

    def test_export(self):
        d = tempfile.mkdtemp()
        try:
            r = export_step_guide(circuit_guide(), d)
            out = Path(r['directory']) if 'directory' in r else next(Path(d).iterdir())
            for f in ('guia.pdf', 'guia.md', 'guia.json'): self.assertTrue((out / f).is_file(), f)
            md = (out / 'guia.md').read_text(encoding='utf-8')
            self.assertIn('Lanterna', md); self.assertIn('Confira', md); self.assertNotIn('Confira: Confira', md)
            self.assertTrue(any('sem imagem' in w for w in r['warnings'])); self.assertTrue(any('esquema elétrico' in w for w in r['warnings']))
            pdf = ' '.join(x.extract_text() for x in PdfReader(out / 'guia.pdf').pages)
            self.assertIn('Materiais', pdf.replace('\n', ' ') + md)
        finally: shutil.rmtree(d)

    def test_images_and_diagram_copied(self):
        from PIL import Image
        src = tempfile.mkdtemp(); d = tempfile.mkdtemp()
        try:
            for n in ('esquema.png', 'p1.png'): Image.new('RGB', (400, 300), 'white').save(Path(src) / n)
            g = circuit_guide(); g['diagram'] = 'esquema.png'; g['steps'][0]['images'] = ['p1.png']
            r = export_step_guide(g, d, base_dir=src); out = Path(r['directory'])
            self.assertFalse(any('esquema elétrico' in w for w in r['warnings']))
            md = (out / 'guia.md').read_text(encoding='utf-8')
            self.assertIn('## Esquema', md)
            for line in md.splitlines():
                if line.startswith('!['): self.assertTrue((out / line.split('(')[1].rstrip(')')).is_file(), line)
            self.assertIn('imagens/01-esquema.png', r['files'])
        finally: shutil.rmtree(src); shutil.rmtree(d)


class GuideCli(unittest.TestCase):
    def test_atelie_cli_exports_guide(self):
        import subprocess, sys
        d = tempfile.mkdtemp()
        try:
            req = Path(d) / 'req.json'; req.write_text(json.dumps(dict(operation='export_step_guide', arguments=dict(guide=circuit_guide())), ensure_ascii=False), encoding='utf-8')
            out = subprocess.run([sys.executable, str(Path(__file__).parent / 'workflow.py'), str(req), '--output-root', str(Path(d) / 'saida')], capture_output=True, text=True)
            r = json.loads(out.stdout); self.assertTrue(r['ok'], r)
            self.assertTrue((Path(r['result']['directory']) / 'guia.pdf').is_file())
        finally: shutil.rmtree(d)


def box():
    def P(i, n, w, h, o, uu, nn): return dict(id=i, name=n, profile=[[0, 0], [w, 0], [w, h], [0, h]], thickness=20, origin=o, u=uu, normal=nn, blank=[w, h, 20])
    parts = [P('F01', 'Fundo', 400, 150, [0, 0, 0], [1, 0, 0], [0, 0, 1]),
             P('L01', 'Lateral frontal', 400, 100, [0, 20, 20], [1, 0, 0], [0, -1, 0]),
             P('L02', 'Lateral traseira', 400, 100, [0, 150, 20], [1, 0, 0], [0, -1, 0]),
             P('T01', 'Cabeceira esquerda', 110, 100, [0, 20, 20], [0, 1, 0], [1, 0, 0]),
             P('T02', 'Cabeceira direita', 110, 100, [380, 20, 20], [0, 1, 0], [1, 0, 0])]
    return create_project('CAIXA-SINT', parts=parts)


class SupplierDocuments(unittest.TestCase):
    """Caixa de tábuas cortada pela madeireira: o caderno vira lista de cortes, sem régua-guia nem tico-tico."""
    @classmethod
    def setUpClass(cls):
        from builder_documents import export_builder_documents
        p = box(); cls.p = p
        b = brief('CAIXA-SINT', 'B'); del b['fields']['sheet']
        b['fields']['purpose']['value'] = 'Caixa de guardar ferramentas'; b['fields']['dimensions_mm']['value'] = [420, 170, 120]
        b['fields']['tools']['value'] = ['furadeira', 'parafusadeira', 'esquadro']
        b['fields']['stock'] = dict(value=[dict(kind='board', material='pinus', size_mm=[3000, 150], thickness_mm=20, thickness_status='nominal_to_measure',
                                                source='madeireira (teste)', cut_by='supplier')], status='confirmed', basis='teste sintético')
        inv = dict(schema_version='1.0', revision=1, units='mm', stock=[dict(id='TB1', material='pinus', width=3000, height=150, thickness=20, grain='x', status='usable', note='tábua comercial, hipótese de teste')], tools=[])
        stages = [dict(title='Fundo e laterais', add=['F01', 'L01', 'L02'], instruction='Instrução sintética.', check='Conferir esquadro.'),
                  dict(title='Cabeceiras', add=['T01', 'T02'], instruction='Instrução sintética.', check='Conferir esquadro.')]
        book = dict(stages=stages, inventory=inv, assignments={x['id']: dict(material='pinus', grain='a', rotate=False) for x in p['parts']},
                    stock_basis='hypothetical', records=[], family=False, cut_settings=dict(kerf=3, margin=0, allowance=0, thickness_tolerance=0.5), title='Caixa (sintético)')
        cls.tmp = tempfile.mkdtemp()
        cls.r = export_builder_documents(p, b, book, cls.tmp)
        cls.front = ' '.join(' '.join(x.extract_text() for x in PdfReader(Path(cls.r['directory']) / 'caderno-construtor.pdf').pages).split())

    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.tmp)

    def test_supplier_list(self):
        self.assertIn('Lista de cortes para a madeireira', self.front); self.assertIn('Tábua TB1', self.front)
        self.assertNotIn('Régua-guia', self.front); self.assertNotIn('tico-tico', self.front.casefold())

    def test_no_house_words(self):
        low = self.front.casefold()
        for w in HOUSE_WORDS: self.assertNotIn(w, low, w)


class CartDocuments(unittest.TestCase):
    """Carrinho com rodas pelo caderno completo: moldes para rodas, sem gabarito de ângulo, sem vão entre rodas."""
    @classmethod
    def setUpClass(cls):
        from builder_documents import export_builder_documents
        p = cart();b=cart_brief('pushed');del b['fields']['sheet']
        b['fields']['dimensions_mm']['value']=[500,340,400]
        b['fields']['tools']['value']=['serra tico-tico','furadeira','esquadro','grampos','régua-guia']
        b['fields']['stock']=dict(value=[dict(kind='board',material='pinus',size_mm=[3000,300],thickness_mm=18,thickness_status='nominal_to_measure',source='teste',cut_by='self')],status='confirmed',basis='teste')
        inv=dict(schema_version='1.0',revision=1,units='mm',stock=[dict(id='TB1',material='pinus',width=3000,height=300,thickness=18,grain='x',status='usable',note='teste'),dict(id='SR1',material='pinus',width=1000,height=60,thickness=40,grain='x',status='usable',note='teste')],tools=[])
        stages=[dict(title='Base e travessas',add=['B01','S01','S02'],instruction='Instrução sintética.',check='Esquadro.'),dict(title='Rodas',add=['R01','R02','R03','R04'],instruction='Instrução sintética.',check='Giram livres.'),dict(title='Puxador',add=['H01'],instruction='Instrução sintética.',check='Firme.')]
        asg={x['id']:dict(material='pinus',grain='a',rotate=True) for x in p['parts']}
        book=dict(stages=stages,inventory=inv,assignments=asg,stock_basis='hypothetical',records=[],family=True,cut_settings=dict(kerf=3,margin=0,allowance=0,thickness_tolerance=0.5),title='Carrinho (sintético)')
        child=dict(task='hand_sand',age_basis='6+ (teste)',supervision='adulto ao lado',material_basis='lixa 120',risk='farpas',control='lixar no veio',check='adulto confere')
        plan=dict(steps=[dict(stage=i+1,minutes=None,basis='sem estimativa',adult='corta e fura',child=child) for i in range(3)],difficulty='beginner',basis='teste')
        dens={x['id']:dict(kg_m3=500,basis='h',status='assumption') for x in p['parts']}
        tech=dict(densities=dens,supports=['R01','R02','R03','R04'],load_cases=[dict(id='PP',kind='self_weight',basis='peso próprio',forces=[])],support_basis='piso plano (teste)',min_margin_mm=10,transfers=[],beam_checks=[],risks=[],friction=dict(mu=0.3,basis='h'),force_points=[dict(label='puxador',height_mm=298,basis='CAD')])
        cls.tmp = tempfile.mkdtemp()
        r = export_builder_documents(p, b, book, cls.tmp, technical=tech, execution_plan=plan, guide_offset_mm=30, template_ids=[])
        cls.d = Path(r['directory'])
        txt = lambda f: ' '.join(' '.join(x.extract_text() for x in PdfReader(cls.d / f).pages).split())
        cls.front, cls.annex, cls.trail = txt('caderno-construtor.pdf'), txt('anexo-tecnico.pdf'), txt('trilha-da-crianca.pdf')

    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.tmp)

    def test_wheel_templates(self):
        self.assertEqual(sorted(x.name for x in (self.d / 'moldes').glob('*.pdf')), ['R01.pdf', 'R02.pdf', 'R03.pdf', 'R04.pdf'])
        self.assertFalse(list(self.d.rglob('gabarito-angulo-*.pdf'))); self.assertIn('molde 1:1', self.front)

    def test_no_gap_between_wheels(self):
        self.assertNotIn('vão real entre R0', self.front); self.assertIn('Tábua TB1', self.front)

    def test_annex(self):
        self.assertIn('rola antes', self.annex); self.assertIn('puxador', self.annex)
        for k in ('forward_wheel_stop', 'turn_lateral', 'edge_support', 'front_collision', 'rear_pull', 'assembly_operations', 'cut_by', 'kind:', 'stock ('): self.assertNotIn(k, self.annex)
        self.assertIn('quem corta: em casa', self.annex); self.assertNotIn('Etapa 02: Definir a união', self.annex)

    def test_trail(self):
        low = self.trail.casefold()
        for w in HOUSE_WORDS: self.assertNotIn(w, low, w)
        self.assertIn('Círculos e voltas', self.trail); self.assertIn('Força e movimento', self.trail)
        self.assertNotIn('Por que um lado é mais fácil', self.trail)


if __name__ == '__main__':
    unittest.main()
