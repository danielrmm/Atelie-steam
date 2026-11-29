"""Demonstração genérica de um agente que utiliza o contrato JSON, sem novo motor CAD.
O gerador de parâmetros abaixo pertence ao exemplo, não ao núcleo geométrico.
"""
from pathlib import Path
import argparse, json, subprocess, sys

ROOT=Path(__file__).resolve().parents[1]


def shelf_parts(w,d,h,t,n):
    """Painéis planos: topo/piso sobrepostos, fundo entre eles, laterais antes do fundo."""
    if n<0 or w<=2*t or d<=t or h<=(n+2)*t or t<=0: raise ValueError('medidas incompatíveis')
    def rect(id,name,a,b,origin,u,normal):
        return dict(id=id,name=name,profile=[[0,0],[a,0],[a,b],[0,b]],thickness=t,
                    origin=origin,u=u,normal=normal,holes=[],cutouts=[],blank=[a,b,t])
    x=[1,0,0];y=[0,1,0];z=[0,0,1];minus_y=[0,-1,0]
    parts=[rect('P01','Piso',w,d,[0,0,0],x,z),rect('P02','Topo',w,d,[0,0,h-t],x,z),
           rect('P03','Fundo',w,h-2*t,[0,d,t],x,minus_y),
           rect('P04','Lateral esquerda',d-t,h-2*t,[0,0,t],y,x),
           rect('P05','Lateral direita',d-t,h-2*t,[w-t,0,t],y,x)]
    gap=(h-(n+2)*t)/(n+1)
    for i in range(n):
        parts.append(rect(f'P{i+6:02d}',f'Prateleira {i+1}',w-2*t,d-t,[t,0,t+(i+1)*gap+i*t],x,z))
    return parts


def run_demo(out):
    out=Path(out).resolve();out.mkdir(parents=True,exist_ok=False)
    def call(label,op,args):
        req=out/f'{label}-pedido.json'; req.write_text(json.dumps(dict(operation=op,arguments=args),ensure_ascii=False,indent=2),encoding='utf-8')
        r=subprocess.run([sys.executable,str(ROOT/'adapters/project_cli.py'),str(req),'--output-root',str(out/'produtos')],capture_output=True,text=True,check=False)
        response=json.loads(r.stdout);(out/f'{label}-resposta.json').write_text(json.dumps(response,ensure_ascii=False,indent=2),encoding='utf-8')
        if not response['ok'] or r.returncode: raise RuntimeError(response)
        return response['result']
    p1=call('01-criar','create_project',dict(project_id='DEMO-ESTANTE',parts=shelf_parts(600,250,650,18,2)))
    p2=call('02-revisar','modify_project',dict(project=p1,expected_revision=1,changes={'parts':shelf_parts(720,250,650,18,3)}))
    summary=[]
    for p in (p1,p2):
        tag=f'R{p["revision"]:03d}'
        v=call(f'{tag}-validar','verify_project',dict(project=p))
        e=call(f'{tag}-exportar','export_project',dict(project=p))
        r=call(f'{tag}-visualizar','render_model',dict(project=p))
        summary.append(dict(revision=p['revision'],geometry=v,export=e['verification'],views=r['files'],exported_files=e['files']))
    (out/'resultado.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output');a=p.parse_args();run_demo(a.output)
