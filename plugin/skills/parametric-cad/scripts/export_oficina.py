#!/usr/bin/env python3
"""Export offline panel-box UI and documented WoodSketch recipe; no native CLI execution."""
import json,sys,re
from pathlib import Path
from painel_box import generate

def export(p,out):
    items,_,_=generate(p)
    if (p['width']-p['door_width'])/2<p['thickness']:
        raise ValueError('Montantes não alcançam as laterais')
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    src=Path(__file__).with_name('oficina.html').read_text(encoding='utf-8')
    values=json.dumps(p,ensure_ascii=False,allow_nan=False).replace('<','\\u003c')
    src=re.sub(r'/\*PARAMS\*/.*?/\*ENDPARAMS\*/',lambda _: '/*PARAMS*/'+values+'/*ENDPARAMS*/',src,count=1,flags=re.S)
    (out/'oficina.html').write_text(src,encoding='utf-8')
    axes=[('x','y'),('x','y'),('x','z'),('y','z'),('y','z'),('x','z'),('x','z'),('x','z')]
    recipe={'name':'Casinha nominal — Ateliê & STEAM','units':'mm','materials':[{'id':'ply','library':'Plywood'}], 'parts':[{'name':a[0]+' '+a[1],'material':'ply','size':[*a[4],p['thickness']],'at':list(a[2]),'length':ax[0],'width':ax[1]} for a,ax in zip(items,axes)]}
    (out/'woodsketch-receita.json').write_text(json.dumps(recipe,ensure_ascii=False,indent=2),encoding='utf-8')
    return recipe
if __name__=='__main__':export(json.loads(Path(sys.argv[1]).read_text()),sys.argv[2])
