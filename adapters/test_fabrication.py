import unittest, copy, sys, random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fabrication import plan_cut, validate_inventory, compare_alternatives, assess_processes
from project_cli import create_project, dispatch
from jsonschema.exceptions import ValidationError

def board(id='S1',w=100,h=100,t=12,grain='none',status='usable',material='ply'):
    return dict(id=id,width=w,height=h,thickness=t,grain=grain,status=status,material=material,note='')
def inv(*s):return dict(schema_version='1.0',revision=1,units='mm',stock=list(s),tools=[])
def project(sizes):
    parts=[dict(id=f'P{i}',name=f'Peça {i}',profile=[[0,0],[w,0],[w,h],[0,h]],thickness=t,origin=[i*1000,0,0],u=[1,0,0],normal=[0,0,1],blank=[w,h,t]) for i,(w,h,t) in enumerate(sizes)]
    return create_project('TEST',parts=parts)
def assign(p,grain='none',rotate=True,material='ply'):return {x['id']:dict(material=material,grain=grain,rotate=rotate) for x in p['parts']}
def plan(p,s,**kw):return plan_cut(p,s,kw.pop('assignments',assign(p)),**kw)
class Tests(unittest.TestCase):
    def test_exact(self):self.assertEqual(plan(project([(90,90,12)]),inv(board()),margin=5)['placed'],1)
    def test_rotation(self):
        p=project([(80,40,12)]);s=inv(board(w=50,h=90));r=plan(p,s,margin=0);self.assertTrue(r['boards'][0]['placements'][0]['rotated']);self.assertEqual(plan(p,s,margin=0,assignments=assign(p,rotate=False))['placed'],0)
    def test_grain(self):
        p=project([(80,40,12)]);s=inv(board(w=50,h=90,grain='y'));self.assertEqual(plan(p,s,margin=0,assignments=assign(p,'a'))['placed'],1);self.assertEqual(plan(p,s,margin=0,assignments=assign(p,'b'))['placed'],0)
    def test_unknown_grain(self):
        p=project([(30,30,12)]);self.assertEqual(plan(p,inv(board()),assignments=assign(p,'a'))['placed'],0)
    def test_material_and_thickness(self):
        p=project([(30,30,12)]);s=inv(board('S1',material='mdf'),board('S2',t=11.9),board('S3',status='inspect'));self.assertEqual(plan(p,s)['placed'],0);self.assertEqual(plan(p,s,thickness_tolerance=.1)['boards'][0]['id'],'S2')
    def test_multi(self):
        p=project([(80,80,12)]*3);s=inv(board('S1'),board('S2'));r=plan(p,s);self.assertEqual((r['placed'],len(r['unplaced']),len(r['boards'])),(2,1,2))
    def test_kerf(self):
        p=project([(50,50,12)]*2);s=inv(board(w=100,h=50));self.assertEqual(plan(p,s,margin=0,kerf=3)['placed'],1);self.assertEqual(plan(p,s,margin=0,kerf=0)['placed'],2)
    def test_allowance(self):
        p=project([(90,90,12)]);self.assertEqual(plan(p,inv(board()),allowance=.1)['placed'],0)
    def test_rounding(self):
        p=project([(90.01,90,12)]);self.assertEqual(plan(p,inv(board(w=100.09)))['placed'],0)
    def test_invalid_inventory(self):
        with self.assertRaises(ValueError):validate_inventory(inv(board(),board()))
        with self.assertRaises(ValidationError):validate_inventory(inv(board(w=-2)))
        with self.assertRaises(ValueError):validate_inventory(inv(board(w=float('nan'))))
    def test_required_assignment(self):
        with self.assertRaises(ValueError):plan(project([(30,30,12)]),inv(board()),assignments={})
    def test_blank_missing_or_small(self):
        p=project([(30,30,12)]);p['parts'][0]['blank']=None
        with self.assertRaises(ValueError):plan(p,inv(board()))
        p['parts'][0]['blank']=[1,1,12]
        with self.assertRaises(ValueError):plan(p,inv(board()))
    def test_invalid_cut(self):
        p=project([(30,30,12)])
        with self.assertRaises(ValueError):plan(p,inv(board()),kerf=-1)
        with self.assertRaises(ValueError):plan(p,inv(board()),margin=float('inf'))
    def test_invariants(self):
        rng=random.Random(8);p=project([(rng.randrange(15,65),rng.randrange(15,65),12) for _ in range(12)]);s=inv(*[board(f'S{i}',w=160,h=120) for i in range(3)]);orig=copy.deepcopy(s);r=plan(p,s);self.assertEqual(s,orig);self.assertEqual(r,plan(p,s));ids=[]
        for b in r['boards']:
            self.assertAlmostEqual(b['gross_mm2'],sum(b[k] for k in ('parts_mm2','margin_mm2','kerf_mm2','remainder_mm2')))
            rs=[q['rect_mm'] for q in b['placements']]+b['remainders_mm'];ids.extend(q['id'] for q in b['placements'])
            for i,(x,y,w,h) in enumerate(rs):
                self.assertTrue(x>=5 and y>=5 and x+w<=b['size_mm'][0]-5+1e-8 and y+h<=b['size_mm'][1]-5+1e-8)
                for X,Y,W,H in rs[:i]:self.assertTrue(x+w<=X+1e-8 or X+W<=x+1e-8 or y+h<=Y+1e-8 or Y+H<=y+1e-8)
            # Replay guillotine cuts against current leaves; verify exact leaf coverage.
            leaves=[[5,5,b['size_mm'][0]-10,b['size_mm'][1]-10]]
            for c in b['cuts']:
                a=c['parent'];self.assertIn(a,leaves);leaves.remove(a);x,y,w,h=a;k=c['kerf_mm'];at=c['at'];new=[[x,y,at-x,h],[at+k,y,x+w-at-k,h]] if c['axis']=='x' else [[x,y,w,at-y],[x,at+k,w,y+h-at-k]];leaves.extend([q for q in new if q[2]>1e-7 and q[3]>1e-7])
                leaves=[[round(v,1) for v in q] for q in leaves]
            self.assertEqual(sorted(leaves),sorted(rs))
        ids.extend(x['id'] for x in r['unplaced']);self.assertEqual(sorted(ids),sorted(x['id'] for x in p['parts']))
    def test_compare(self):
        a=project([(91,91,12)]);b=project([(90,90,12)]);r=compare_alternatives([dict(label='A',project=a,assignments=assign(a)),dict(label='B',project=b,assignments=assign(b))],inv(board()));self.assertEqual(r['ranked'][0]['label'],'B')
    def test_processes(self):
        s=inv(board());s['tools']=[dict(id='T1',name='Serra',status='available',processes=['corte reto'],note='')];r=assess_processes(s,['corte reto','furação']);self.assertEqual(r['processes'][0]['available_tool_ids'],['T1']);self.assertEqual(r['processes'][1]['available_tool_ids'],[])
    def test_dispatch(self):self.assertEqual(dispatch({'operation':'validate_inventory','arguments':{'inventory':inv(board())}},'.')['stock_records'],1)
    def test_export(self):
        import tempfile
        p=project([(30,30,12)]);args=dict(project=p,inventory=inv(board()),assignments=assign(p));req=dict(operation='export_cut_plan',arguments=args)
        with tempfile.TemporaryDirectory() as d:
            r=dispatch(req,d);self.assertEqual(set(r['files']),{'plano-corte.png','plano-corte.svg','plano-corte.json','alocacao.csv'});self.assertEqual(r['plan']['placed'],1)
            with self.assertRaises(FileExistsError):dispatch(req,d)
if __name__=='__main__':unittest.main(verbosity=2)
