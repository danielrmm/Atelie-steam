"""Generic samples only; no fabrication approval."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adapters'))
from test_hardware import stacked,screw,dowel,fixture,bracket
from hardware import model_hardware,export_hardware
from hardware_guide import export_hardware_guide
from connections import audit_delivery
if __name__=='__main__':
 root=Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=False);result=[]
 for p,rs in [(stacked(),[screw(),dowel()]),(fixture(),[bracket()])]:
  r=model_hardware(p,1,rs);e=export_hardware(r,root);g=export_hardware_guide(r,root);result.append(dict(model=r,export=e,guide=g))
 (root/'resultados.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
