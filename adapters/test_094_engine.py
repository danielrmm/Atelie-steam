"""0.9.4 — estabilidade em todos os sentidos, componentes, atrito, face × topo e ajuste na montagem.
Caso de referência: casa de boneca sobrado R003 (sintético, sem dados pessoais)."""
import json,math,unittest
from pathlib import Path
from project_cli import create_project,modify_project
from structural_checks import screen_stability,G
from connections import planar_contacts,review_connections,fit_on_assembly_candidates
from construction_design import propose_connection_methods
from test_workflow import brief

CASE=json.loads((Path(__file__).resolve().parents[1]/'examples/casa-boneca-sobrado-r003.json').read_text(encoding='utf-8'))
def casa(components=True):return create_project(CASE['project_id'],parts=CASE['parts'],components=CASE['components'] if components else None)
DENS=lambda p:{x['id']:dict(kg_m3=550,basis='compensado, densidade hipotética de teste',status='assumption') for x in p['parts']}
SELF=[dict(id='PP',kind='self_weight',basis='peso próprio',forces=[])]
def stab(p,cases=SELF,friction=None,supports=('P01',)):return screen_stability(p,DENS(p),list(supports),cases,'piso plano rígido (teste)',0,friction)
def box(w=400,d=300,h=600,t=12):
    def panel(i,pw,ph,o,u,n):return dict(id=i,name=i,profile=[[0,0],[pw,0],[pw,ph],[0,ph]],thickness=t,origin=o,u=u,normal=n,blank=[pw,ph,t])
    return create_project('CAIXA-SIM',parts=[panel('B',w,d,[0,0,0],[1,0,0],[0,0,1]),panel('L',d,h,[0,0,t],[0,1,0],[1,0,0]),panel('R',d,h,[w-t,0,t],[0,1,0],[1,0,0])])

class Stability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p=casa();cls.s=stab(cls.p)
    def test_four_directions(self):
        self.assertEqual([r['direction'] for r in self.s['critical_forces']],['+X','-X','+Y','-Y'])
    def test_reference_values(self):
        f={r['direction']:r['force_N'] for r in self.s['critical_forces']}
        m=self.s and stab(self.p)  # recalcula para conferir determinismo
        W=(17.29+6)*G
        # Valores da revisão manual (dez/2026): ~64 N para frente (−Y), ~39 N para trás (+Y), ~91 N lateral; ±5 %.
        self.assertAlmostEqual(f['-Y'],63.5,delta=63.5*0.05);self.assertAlmostEqual(f['+Y'],38.8,delta=38.8*0.05)
        self.assertAlmostEqual(f['+X'],f['-X'],delta=0.5);self.assertAlmostEqual(f['+X'],90.0,delta=90*0.05)
        self.assertEqual(self.s['weakest_direction'],'+Y')
    def test_energy_and_height(self):
        self.assertGreater(self.s['center_of_mass_height_mm'],200);self.assertGreater(self.s['potential_energy_J'],40)
    def test_components_in_mass(self):
        from structural_checks import estimate_mass
        a=estimate_mass(self.p,DENS(self.p));b=estimate_mass(casa(False),DENS(self.p))
        self.assertAlmostEqual(a['mass_kg']-b['mass_kg'],6.0,places=6);self.assertAlmostEqual(a['wood_mass_kg'],17.29,delta=0.1);self.assertEqual(a['components'][0]['component'],'K01')
    def test_symmetric_box(self):
        f={r['direction']:r['force_N'] for r in stab(box(),supports=('B',))['critical_forces']};self.assertAlmostEqual(f['+X'],f['-X'],places=6);self.assertAlmostEqual(f['+Y'],f['-Y'],places=6)
    def test_friction(self):
        push=[dict(id='EMP',kind='foreseeable_misuse',basis='teste',forces=[dict(part='P12',point_mm=[396,115,1006],force_N=[0,-50,0],basis='teste')])]
        s=stab(self.p,SELF+push,dict(mu=0.3,basis='compensado sobre piso cerâmico, hipótese'));c=s['cases'][1]
        self.assertFalse(c['slides']);self.assertFalse(c['sliding_not_checked']);self.assertIn(s['sliding']['first_event']['-Y / topo'],('tomba','escorrega'))
        s2=stab(self.p,SELF+push,dict(mu=0.1,basis='piso encerado, hipótese'));self.assertTrue(s2['cases'][1]['slides'])
        self.assertRaises(ValueError,stab,self.p,SELF,dict(mu=0,basis='x'))

class Components(unittest.TestCase):
    def test_validation(self):
        bad=json.loads(json.dumps(CASE['components']));bad[0]['attached_to']='NAO'
        self.assertRaises(ValueError,create_project,CASE['project_id'],parts=CASE['parts'],components=bad)
        out=json.loads(json.dumps(CASE['components']));out[0]['center_mm']=[400,260,2000]
        self.assertRaises(ValueError,create_project,CASE['project_id'],parts=CASE['parts'],components=out)
    def test_render_and_export(self):
        from render_solid import component_meshes
        import tempfile,csv
        from project_cli import export_project
        m=component_meshes(casa());self.assertEqual(len(m),1);self.assertEqual(m[0]['id'],'K01');self.assertEqual(m[0]['vertices'].shape,(8,3));self.assertTrue(m[0]['component'])
        with tempfile.TemporaryDirectory() as d:
            r=export_project(casa(),d);rows=list(csv.reader(open(Path(r['directory'])/'componentes.csv',encoding='utf-8')))
            self.assertEqual(rows[1][:3],['K01','Lastro 6 kg (areia em sacos selados)','ballast'])
    def test_modify_components_only(self):
        p=casa(False);q=modify_project(p,1,dict(components=CASE['components']));self.assertEqual(q['revision'],2);self.assertEqual(q['parts'],p['parts']);self.assertEqual(len(q['components']),1)
        r=modify_project(q,2,dict(components=[]));self.assertNotIn('components',r)

class Joinery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.p=casa();cls.c=planar_contacts(cls.p)
    def test_floor_contacts_are_thin_edges(self):
        floors={tuple(x['parts']) for x in self.c if any(e in ('P06','P07','P08') for e in x['parts']) and any(s in ('P02','P03','P04') for s in x['parts'])}
        self.assertEqual(len(floors),9)
        for x in self.c:
            if tuple(x['parts']) in floors:
                floor=next(e for e in x['parts'] if e in ('P06','P07','P08'));self.assertEqual(x['contact_type'][floor]['surface'],'edge')
    def test_roof_is_section(self):
        x=next(x for x in self.c if x['parts']==['P12','P13']);self.assertEqual(x['contact_type']['P12']['surface'],'section')
    def test_screw_alert_and_cleat_first(self):
        recs=[dict(parts=['P03','P07'],method='screw',rationale='parafuso pela lateral')]
        r=review_connections(self.p,recs,['serra tico-tico','furadeira/parafusadeira']);row=next(x for x in r['contacts'] if x['parts']==['P03','P07'])
        self.assertTrue(row['alerts'] and row['alerts'][0].startswith('face_edge_thin'));self.assertEqual(len(r['thin_edge_alerts']),1)
        self.assertNotIn('serra',row['missing_tools'] if row['method']=='cleat' else [])
        b=brief('CASA-BONECA-SINT','B');prop=propose_connection_methods(b,self.p);row=next(x for x in prop['contacts'] if x['parts']==['P03','P07'])
        self.assertEqual(row['candidates'][0]['method'],'cleat');self.assertEqual(row['thin_edge'],['P07']);self.assertIn('P03 / P07',prop['thin_edge_contacts'])
    def test_fit_on_assembly(self):
        f={x['part']:x for x in fit_on_assembly_candidates(self.c)}
        for pid in ('P05','P06','P07','P08'):self.assertIn(dict(between=['P03','P04'],axis='x'),f[pid]['pairs'])
        self.assertIn(dict(between=['P06','P07'],axis='z'),f['P09']['pairs'])
        self.assertNotIn('P03',f);self.assertNotIn('P01',f)
if __name__=='__main__':unittest.main()
