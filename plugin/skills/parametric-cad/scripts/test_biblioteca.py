import json,math,sys,os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

def verify(d):
 parts=d['parts'];p=d['p'];assert len({a['id'] for a in parts})==len(parts)
 assert all(all(v>0 for v in a['d']) and abs(math.prod(a['d'])-math.prod(a['b'])*p['t'])<1e-4 for a in parts)
 for i,a in enumerate(parts):
  for b in parts[i+1:]:assert any(min(a['o'][k]+a['d'][k],b['o'][k]+b['d'][k])-max(a['o'][k],b['o'][k])<=1e-7 for k in range(3))
 placed=d['placed'];by={a['id']:a for a in parts};assert set(by)=={a['id'] for a in placed}|set(d['missing']);assert not ({a['id'] for a in placed}&set(d['missing']))
 for i,a in enumerate(placed):
  assert sorted([a['w'],a['h']])==sorted(by[a['id']]['b']);assert a['x']>=p['margin'] and a['y']>=p['margin'] and a['x']+a['w']<=p['SW']-p['margin']+1e-7 and a['y']+a['h']<=p['SH']-p['margin']+1e-7
  for b in placed[i+1:]:assert any([a['x']+a['w']+p['kerf']<=b['x']+1e-7,b['x']+b['w']+p['kerf']<=a['x']+1e-7,a['y']+a['h']+p['kerf']<=b['y']+1e-7,b['y']+b['h']+p['kerf']<=a['y']+1e-7])
 return {'pieces':len(parts),'missing':len(d['missing']),'area_mm2':d['area'],'geometry_and_stock_checks':True}

def test(out):
 out=Path(out);res={'scenarios':[],'browsers':[],'cad':[]};source=(out/'oficina-04.html').read_text();res['navigation']='HTML injetado no Chromium (file:// bloqueado por política do ambiente)' 
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or None,headless=True,args=['--no-sandbox','--allow-file-access-from-files']);
  for width in [390,834,1200]:
   page=b.new_page(viewport={'width':width,'height':1210},java_script_enabled=False);page.set_content(source);assert page.locator('#staticModel').is_visible();assert page.locator('#staticModel').evaluate('(el)=>el.complete&&el.naturalWidth>0');assert page.locator('.gallery img').count()==4;assert page.locator('#bom tr').count()==8;assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');res['browsers'].append({'width':width,'javascript':False,'static_model_visible':True,'all_gallery_images_loaded':page.locator('.gallery img').evaluate_all('(els)=>els.every(e=>e.complete&&e.naturalWidth>0)')});assert res['browsers'][-1]['all_gallery_images_loaded'];
   if width==834:page.screenshot(path=str(out/'tablet-sem-js.png'))
   page.close()
  page=b.new_page(viewport={'width':834,'height':1210});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(source);assert page.locator('#liveModel').is_visible();assert page.locator('#liveModel polygon').count()==24
  for key,count in [('cat',8),('shelf',7),('tray',5),('mini',6)]:
   page.locator('#type').select_option(key);assert page.locator('#bom tr').count()==count;assert page.locator('#liveModel polygon').count()==count*3
   d=page.evaluate('(k)=>compute(k,defaults(k))',key);r=verify(d);assert not d['missing'];res['scenarios'].append({'type':key,'scenario':'nominal',**r});
   for mode in ['redimensionado','estoque insuficiente','rotacao']:
    d=page.evaluate('([k,m])=>{let p=defaults(k);if(m==="redimensionado")p.W+=100;if(m==="estoque insuficiente"){p.SW=100;p.SH=100;}if(m==="rotacao")p.rotate=true;return compute(k,p)}',[key,mode]);r=verify(d);assert (r['missing']>0) if mode=='estoque insuficiente' else True;res['scenarios'].append({'type':key,'scenario':mode,**r})
   old=page.locator('#bom tr').first.inner_text();page.locator('#W').fill('800');assert page.locator('#bom tr').first.inner_text()!=old;page.locator('#t').fill('0');assert page.locator('#error').inner_text();assert page.locator('#csv').is_disabled();page.locator('#reset').click();assert page.locator('#bom tr').count()==count;page.locator('#expl').fill('95');assert page.locator('#liveModel circle').count()==count;page.locator('#stage').select_option('1');assert page.locator('#liveModel polygon').count()==3;page.locator('#stage').select_option('0');page.locator('#expl').fill('0');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');
  page.locator('#type').select_option('cat');page.screenshot(path=str(out/'tablet-com-js.png'));assert not errors,errors;res['browsers'].append({'width':834,'javascript':True,'models_tested':4,'errors':errors,'invalid_inputs_blocked':True,'explode_and_stage':True});b.close()
 # Optional real BREP export and reimport. Preserve independent solids.
 try:
  import cadquery as cq
  for key in ['cat','shelf','tray','mini']:
   d=json.loads((out/f'{key}-parametros.json').read_text());parts=d['parts'];solids=[cq.Solid.makeBox(*a['d'],cq.Vector(*a['o'])) for a in parts];assert all(s.isValid() for s in solids);comp=cq.Compound.makeCompound(solids);path=out/f'{key}.step';cq.exporters.export(comp,str(path));re=cq.importers.importStep(str(path)).solids().vals();assert len(re)==len(parts);assert abs(sum(s.Volume() for s in re)-d['volume'])<max(0.01,d['volume']*1e-7);res['cad'].append({'type':key,'solids_reimported':len(re),'volume_match':True})
 except ImportError:res['cad']='CadQuery indisponível'
 (out/'testes.json').write_text(json.dumps(res,ensure_ascii=False,indent=2));print(json.dumps(res,ensure_ascii=False))
if __name__=='__main__':test(sys.argv[1])
