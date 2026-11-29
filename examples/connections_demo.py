"""Exemplo público genérico. A interface não dimensiona resistência ou ferragens."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adapters'))
from project_cli import create_project,dispatch

def run(root):
    parts=[dict(id='P01',name='Base',profile=[[0,0],[100,0],[100,100],[0,100]],thickness=9,origin=[0,0,0],u=[1,0,0],normal=[0,0,1],blank=[100,100,9]),dict(id='P02',name='Parede',profile=[[0,0],[100,0],[100,80],[0,80]],thickness=9,origin=[0,9,9],u=[1,0,0],normal=[0,-1,0],blank=[100,80,9])]
    p=create_project('DEMO-CANTO',parts=parts); records=[dict(parts=['P01','P02'],method='cleat',rationale='Proposta de aumentar área de contato; reforço ainda não modelado.')]
    result=dispatch({'operation':'export_connection_guide','arguments':dict(project=p,records=records,available_tools=['serra','esquadro'])},root)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':run(Path(sys.argv[1]))
