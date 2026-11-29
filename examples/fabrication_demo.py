"""Estoque e alternativas fictícios; nunca usar como cadastro real."""
from pathlib import Path
import json, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adapters'))
from project_cli import dispatch
from conversational_shelf import shelf_parts

def inventory():
    def s(id,w,h,status='usable',t=18):return dict(id=id,material='compensado',width=w,height=h,thickness=t,grain='x',status=status,note='Estoque demonstrativo, não medido')
    return dict(schema_version='1.0',revision=1,units='mm',stock=[s('S01',640,640),s('S02',1250,510),s('S03',1250,260),s('S04',620,510),s('S05',800,650,'reserved'),s('S06',900,450,t=15)],tools=[dict(id='T01',name='Serra (hipotética)',status='available',processes=['corte reto'],note='capacidade não confirmada'),dict(id='T02',name='Furadeira (hipotética)',status='inspect',processes=['furação'],note='conferir antes de usar')])
def main(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False); inv=inventory();alts=[]
    for w in (720,650,600,580):
        p=dispatch(dict(operation='create_project',arguments=dict(project_id=f'DEMO-ESTANTE-{w}',parts=shelf_parts(w,250,650,18,3))),out)
        # No sample, eixo A acompanha o veio, com rotação condicionada à orientação.
        a={q['id']:dict(material='compensado',grain='a' if q['id'] not in ('P04','P05') else 'b',rotate=True) for q in p['parts']}
        alts.append(dict(label=f'{w} mm',project=p,assignments=a))
    settings=dict(kerf=3,margin=5,allowance=0,thickness_tolerance=0)
    req=dict(operation='compare_alternatives',arguments=dict(alternatives=alts,inventory=inv,settings=settings));result=dispatch(req,out)
    for name,data in [('inventario-demo',inv),('pedido-comparacao',req),('comparacao',result),('processos',dispatch(dict(operation='assess_processes',arguments=dict(inventory=inv,processes=['corte reto','furação','rasgo'])),out))]:
        (out/f'{name}.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    best=result['ranked'][0]; p=next(x['project'] for x in alts if x['label']==best['label']); (out/'projeto-candidato.json').write_text(json.dumps(p,indent=2,ensure_ascii=False))
    for x in result['ranked']:
        p=x['plan']; print(x['label'],p['placed'],p['required'],len(p['boards']),p['utilization_percent'],[b['id'] for b in p['boards']], [q['id'] for q in p['unplaced']])
if __name__=='__main__':main(sys.argv[1])
