#!/usr/bin/env python3
"""Recompute geometry from exported 0.4 parameters; export independent solids and verify STEP reimport."""
import sys,json,subprocess,math
from pathlib import Path
import cadquery as cq
HERE=Path(__file__).parent

def export(source,out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 raw=json.loads(Path(source).read_text());key,p=raw['key'],raw['p']
 command="const e=require(process.argv[1]);const x=JSON.parse(process.argv[2]);let d=e.compute(x.key,x.p);console.log(JSON.stringify({d,csv:e.csv(d),scad:e.scad(d)}))"
 x=json.loads(subprocess.check_output(['node','-e',command,str(HERE/'biblioteca.js'),json.dumps({'key':key,'p':p},allow_nan=False)],text=True));d=x['d']
 solids=[cq.Solid.makeBox(*a['d'],cq.Vector(*a['o'])) for a in d['parts']];assert all(s.isValid() for s in solids)
 for i,a in enumerate(solids):
  for b in solids[i+1:]:assert a.intersect(b).Volume()<1e-6
 step=out/f'{key}.step';cq.exporters.export(cq.Compound.makeCompound(solids),str(step));re=cq.importers.importStep(str(step)).solids().vals();assert len(re)==len(solids) and all(s.isValid() for s in re);assert abs(sum(s.Volume() for s in re)-d['volume'])<max(.01,d['volume']*1e-7)
 (out/f'{key}-parametros.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));(out/f'{key}-pecas.csv').write_text(x['csv']);(out/f'{key}.scad').write_text(x['scad']);report={'model':key,'solids_reimported':len(re),'volume_mm3':sum(s.Volume() for s in re),'geometria_nominal_verificada':True,'missing_stock':d['missing'],'status':'preliminar; fixações e segurança pendentes'};(out/'verificacao-step.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));return report
if __name__=='__main__':print(export(sys.argv[1],sys.argv[2]))
