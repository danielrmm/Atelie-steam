"""0.9.4 — caderno do construtor legível para iniciante (caso sintético da casa de boneca R003)."""
import re,tempfile,unittest,shutil
from pathlib import Path
from pypdf import PdfReader
from builder_documents import export_builder_documents,audit_builder_documents
from builder_layout import consolidate_pending,cut_steps,tracing_rows,angles_in_project,fmt_mm
from test_094_engine import casa,DENS
from test_workflow import brief

def inputs():
    p=casa();b=brief('CASA-BONECA-SINT','B');b['fields']['dimensions_mm']['value']=[800,450,1050];b['fields']['tools']['value']=['serra','furadeira','parafusadeira','grampos','régua-guia','esquadro']
    S,G='screw','glue'
    pairs={('P01','P02'):S,('P01','P03'):S,('P01','P04'):S,('P01','P05'):S,('P02','P03'):S,('P02','P04'):S,('P02','P06'):S,('P02','P07'):S,('P02','P08'):S,('P02','P09'):S,('P02','P10'):S,('P02','P12'):S,('P02','P13'):S,
      ('P03','P05'):S,('P04','P05'):S,('P03','P06'):S,('P03','P07'):S,('P03','P08'):S,('P04','P06'):S,('P04','P07'):S,('P04','P08'):S,('P03','P11'):'contact_only',('P04','P11'):'contact_only',
      ('P05','P06'):G,('P06','P09'):S,('P07','P09'):S,('P07','P10'):S,('P08','P10'):S,('P08','P11'):S,('P11','P12'):S,('P11','P13'):S,('P12','P13'):G}
    records=[dict(parts=list(k),method=m,rationale='Caso sintético: cola PVA e parafuso com pré-furo') for k,m in pairs.items()]
    stages=[dict(title=t,add=a,instruction='Instrução sintética de teste.',check='Conferir esquadro.') for t,a in [('Base',['P01']),('Fundo e lateral',['P02','P03']),('Lateral direita',['P04']),('Rodapé e lastro',['P05']),('Piso térreo',['P06']),('Divisória',['P09']),('Piso superior',['P07']),('Divisória superior',['P10']),('Forro',['P08']),('Frontão',['P11']),('Telhado',['P12','P13'])]]
    inv=dict(schema_version='1.0',revision=1,units='mm',stock=[dict(id='CH1',material='compensado',width=2200,height=1600,thickness=12,grain='none',status='usable',note='formato comercial, hipótese de teste')],tools=[])
    book=dict(stages=stages,inventory=inv,assignments={x['id']:dict(material='compensado',grain='none',rotate=True) for x in p['parts']},stock_basis='hypothetical',records=records,family=True,cut_settings=dict(kerf=3,margin=10,allowance=0,thickness_tolerance=0.5),title='Casa de boneca (sintético)')
    ball=[]
    cases=[dict(id='PP',kind='self_weight',basis='peso próprio',forces=[]),dict(id='USO',kind='intended_use',basis='bonecas, 20 N, hipótese',forces=[dict(part='P07',point_mm=[400,260,438],force_N=[0,0,-20],basis='teste')]),
           dict(id='PUXAO',kind='foreseeable_misuse',basis='puxão de 50 N para frente, hipótese',forces=[dict(part='P12',point_mm=[396,115,1006],force_N=[0,-50,0],basis='teste')])]
    tech=dict(densities=DENS(p),supports=['P01'],load_cases=cases,support_basis='piso plano rígido (teste)',min_margin_mm=20,transfers=[],beam_checks=[],risks=[],friction=dict(mu=0.3,basis='compensado sobre cerâmica, hipótese'))
    child=dict(task='hand_sand',age_basis='6+ anos (teste)',supervision='adulto ao lado',material_basis='lixa 120 em taco',risk='farpas',control='lixar no sentido do veio',check='adulto confere')
    plan=dict(steps=[dict(stage=i+1,minutes=None,basis='tempo não estimado',adult='corta, fura e parafusa',child=child) for i in range(len(stages))],difficulty='beginner',basis='teste')
    return p,b,book,tech,plan

class Builder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.mkdtemp();p,b,book,tech,plan=inputs();cls.p=p
        cls.r=export_builder_documents(p,b,book,cls.tmp,technical=tech,execution_plan=plan,template_ids=['P12'],guide_offset_mm=30)
        d=Path(cls.r['directory']);cls.d=d
        cls.front='\n'.join(x.extract_text() for x in PdfReader(d/'caderno-construtor.pdf').pages)
        cls.annex='\n'.join(x.extract_text() for x in PdfReader(d/'anexo-tecnico.pdf').pages)
    @classmethod
    def tearDownClass(cls):shutil.rmtree(cls.tmp)
    def test_integrity(self):a=audit_builder_documents(self.p,self.d);self.assertTrue(a['document_integrity'],a);self.assertTrue(a['checks']['trail'])
    def test_trail_file(self):
        t=' '.join(' '.join(x.extract_text() for x in PdfReader(self.d/'trilha-da-crianca.pdf').pages).split())
        self.assertIn('Trilha da criança',t);self.assertIn('Por que as coisas tombam?',t);self.assertIn('3,9 kgf',t)
    def test_cut_steps(self):
        self.assertIn('Como cortar',self.front);self.assertRegex(self.front,r'Corte 1: no retalho');self.assertIn('Chapa CH1',self.front);self.assertIn('Régua-guia a',self.front)
    def test_tracing(self):self.assertIn('Folhas de traçagem',self.front);self.assertIn('medir o vão real entre P03 e P04',' '.join(self.front.split()));self.assertIn('canto a 74 mm da esquerda',self.front.replace('\n',' '))
    def test_grouped_pending(self):
        part=self.front.split('O que falta resolver')[1].split('Ferramentas')[0];lines=[l for l in part.splitlines() if l.startswith('[ ]')]
        self.assertTrue(0<len(lines)<=15,len(lines));self.assertNotIn('Etapa 04: Especificar',self.front)
    def test_adult_once(self):self.assertIn('Em todas as etapas, o adulto faz',self.front);self.assertLessEqual(self.front.count('corta, fura e parafusa'),1);self.assertLessEqual(self.front.count('lixar manualmente'),1)
    def test_no_three_decimals_in_shop_text(self):
        shop=self.front.split('Montagem e participação familiar')[1].split('Moldes e fichas')[0]
        self.assertIsNone(re.search(r'\d[.,]\d{3}\b',shop))
    def test_angle_template(self):self.assertTrue((self.d/'gabaritos/gabarito-angulo-25_0.pdf').is_file());self.assertIn('Cortes inclinados',self.front)
    def test_annex_readable(self):
        self.assertIsNone(re.search(r'\w\[\d+\]\.',self.annex));self.assertNotRegex(self.annex,r'(?m)^(mass|stability|load_paths|safety)$')
        flat=' '.join(self.annex.split())
        for h in ('Massa e centro de massa','Estabilidade','Sentido mais fraco','Força (N)','não escorrega','Experiência (confirmado): iniciante','nominal, a medir'):self.assertIn(h,flat)
        self.assertNotIn('Etapa 04: Especificar',self.annex);self.assertNotIn('[64.0, 170.0]',self.annex)
    def test_generic_diagram_omitted_for_section(self):
        text='\n'.join(x.extract_text() for x in PdfReader(self.d/'caderno-integrado/manual-construtivo.pdf').pages)
        self.assertIn('Esquema genérico omitido',text.replace('\n',' '))
        self.assertIn('Topo fino recebendo parafuso',text.replace('\n',' '))

class Trail(unittest.TestCase):
    def test_trail_build(self):
        from steam_trail import build_trail
        p,b,book,tech,plan=inputs()
        from structural_checks import review_technical
        t=build_trail(p,b,dict(stability=dict(critical_forces=[dict(direction='+Y',force_N=38.4,force_kgf=3.9),dict(direction='-Y',force_N=62.8,force_kgf=6.4)],weakest_direction='+Y',center_of_mass_height_mm=331)))
        titles=[s['title'] for s in t['sessions']];self.assertIn('Por que as coisas tombam?',titles);self.assertIn('Ângulos de verdade',titles)
        tomb=next(s for s in t['sessions'] if s['title']=='Por que as coisas tombam?');self.assertIn('3,9 kgf',tomb['question']);self.assertIn('+Y',tomb['question'])
        med=next(s for s in t['sessions'] if s['title']=='Medir e comparar');self.assertIn('64 × 170 mm',med['question'])
        for s in t['sessions']:
            for k in ('objective','question','materials','activity','safety','record','project_data'):self.assertTrue(s[k].strip())
            self.assertNotRegex(s['activity'].lower(),r'criança (corta|fura|serra)')
    def test_no_stability_session_without_screening(self):
        from steam_trail import build_trail
        p,b,*_=inputs();self.assertNotIn('Por que as coisas tombam?',[s['title'] for s in build_trail(p,b)['sessions']])

class Layout(unittest.TestCase):
    def test_fmt(self):self.assertEqual([fmt_mm(990.523),fmt_mm(12),fmt_mm(186.74)],['990,5','12','186,5'])
    def test_consolidate(self):
        r=consolidate_pending([f'Etapa {i:02d}: Especificar parafuso e pré-furo: P0{i} / P10' for i in range(1,9)]+['P03-C01: verificar abertura montada','P04-C02: verificar abertura montada'])
        self.assertEqual(r['groups'],2);self.assertEqual(len(r['lines']['antes de comprar']),1);self.assertIn('8 itens',r['lines']['antes de comprar'][0])
    def test_limit(self):
        r=consolidate_pending([f'Item distinto número {i}' for i in range(30)]);self.assertEqual(sum(len(v) for v in r['lines'].values()),15);self.assertEqual(r['hidden'],15)
    def test_angles(self):self.assertEqual(angles_in_project(casa()),[25.0])
    def test_tracing_rect(self):
        p=next(x for x in casa()['parts'] if x['id']=='P03');t=tracing_rows(p);self.assertIsNone(t['outline']);self.assertEqual(len(t['cutouts']),4)
    def test_cut_steps_empty(self):self.assertEqual(cut_steps(None),[])
    def test_cut_steps_without_offset(self):
        plan=dict(boards=[dict(id='CH1',size_mm=[1000,500],cuts=[dict(axis='x',parent=[10,10,980,480],at=410,kerf_mm=3)])])
        st=cut_steps(plan,10);self.assertEqual(len(st),2);self.assertIn('marque a 400 mm da borda esquerda',st[1]['text']);self.assertIn('sapata',st[0]['text'])
if __name__=='__main__':unittest.main()
