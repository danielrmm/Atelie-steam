#!/usr/bin/env python3
"""Build standalone HTML with a raster initial view; requires node and cairosvg."""
import base64, json, subprocess, sys, html
from pathlib import Path
import cairosvg
HERE=Path(__file__).parent

def export(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 js=(HERE/'biblioteca.js').read_text()
 gen="""const e=require(process.argv[1]);let o={};for(let k in e.presets){let d=e.compute(k,e.defaults(k));o[k]={data:d,view:e.projection(d),exploded:e.projection(d,-55,26,0.95),cut:e.cutting(d),csv:e.csv(d),scad:e.scad(d)}}console.log(JSON.stringify(o))"""
 models=json.loads(subprocess.check_output(['node','-e',gen,str(HERE/'biblioteca.js')],text=True))
 def svg(body,w=760,h=430):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Arial,sans-serif">{body}</svg>'
 def encode(b):return 'data:image/png;base64,'+base64.b64encode(b).decode()
 gallery=[]
 for k,m in models.items():
  for mode in ['view','exploded','cut']:
   v=svg(m[mode]); (out/f'{k}-{mode}.svg').write_text(v)
   cairosvg.svg2png(bytestring=v.encode(),write_to=str(out/f'{k}-{mode}.png'),output_width=1140,output_height=645)
  (out/f'{k}-pecas.csv').write_text(m['csv']);(out/f'{k}.scad').write_text(m['scad']);(out/f'{k}-parametros.json').write_text(json.dumps(m['data'],ensure_ascii=False,indent=2))
  gallery.append(f'<article><img alt="{html.escape(m["data"]["p"]["name"])}" src="{encode((out/f"{k}-view.png").read_bytes())}"><h3>{html.escape(m["data"]["p"]["name"])}</h3><p>{len(m["data"]["parts"])} peças · {m["data"]["p"]["W"]} × {m["data"]["p"]["D"]} × {m["data"]["p"]["H"]} mm</p></article>')
 d=models['cat']['data']; rows=''.join(f'<tr><td>{a["id"]}</td><td>{a["name"]}</td><td>{a["b"][0]}</td><td>{a["b"][1]}</td><td>{d["p"]["t"]}</td></tr>' for a in d['parts'])
 template=(HERE/'biblioteca-template.html').read_text(); template=template.replace('<!--STATIC_PNG-->',encode((out/'cat-view.png').read_bytes())).replace('<!--STATIC_ROWS-->',rows).replace('<!--GALLERY-->', ''.join(gallery)).replace('<!--ENGINE-->',js)
 (out/'oficina-04.html').write_text(template,encoding='utf-8')
 return models
if __name__=='__main__':export(sys.argv[1])
