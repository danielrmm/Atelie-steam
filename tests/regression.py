"""Executa testes legados em diretório temporário, sem sobrescrever projetos."""
import argparse, subprocess, sys, tempfile, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
S=ROOT/'plugin/skills/parametric-cad/scripts'
if not (S/'paineis_livres.py').is_file():S=ROOT.parent/'scripts'
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--browser',action='store_true');args=parser.parse_args()
    env=dict(os.environ, MPLBACKEND='Agg', PYTHONDONTWRITEBYTECODE='1')
    with tempfile.TemporaryDirectory(prefix='atelie-regressao-') as d:
        p=Path(d);v06=p/'v06';v04=p/'v04';v06.mkdir();v04.mkdir()
        jobs=[['test_componentes.py',str(p/'v05.json')],['marcenaria.py',str(v06)],['detalhes_caixa.py',str(v06)],['test_paineis_livres.py']]
        if args.browser:jobs.extend([['export_biblioteca.py',str(v04)],['test_biblioteca.py',str(v04)]])
        for job in jobs:subprocess.run([sys.executable,*job],cwd=S,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_project_cli.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_render_project.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_fabrication.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_connections.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_physical_connections.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_hardware.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_reference_library.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_design_visual.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_visual_guide.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_assembly_manual.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_fabrication_book.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_workflow.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_construction_design.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_structural_checks.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_builder_documents.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_validation_cases.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_corrective_cycle.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_project_continuity.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_corrective_runner.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_092_documents.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_094_inputs.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_094_engine.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_094_documents.py')],cwd=ROOT,env=env,check=True)
    subprocess.run([sys.executable,str(ROOT/'adapters/test_094_generic.py')],cwd=ROOT,env=env,check=True)
    if args.browser:subprocess.run([sys.executable,str(ROOT/'adapters/test_092_browser.py')],cwd=ROOT,env=env,check=True)
    print('Regressões concluídas')
if __name__=='__main__':main()
