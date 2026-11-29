"""Ateliê 0.8: planejamento guilhotinado heurístico, em grade conservadora de 0,1 mm.
O estoque é somente lido. Cada registro representa uma peça física distinta.
"""
import math, re, copy
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from pathlib import Path
import json
from jsonschema import Draft202012Validator
SCHEMA=Draft202012Validator(json.loads(Path(__file__).with_name('inventory.schema.json').read_text()))

def tick(v, up=True):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<=v<=10000: raise ValueError('medida inválida (0–10000 mm)')
    return int((Decimal(str(v))*10).to_integral_value(rounding=ROUND_CEILING if up else ROUND_FLOOR))
def mm(r):return [x/10 for x in r]
def area(r):return r[2]*r[3]
def rect(x,y,w,h):return (x,y,w,h)

def validate_inventory(inventory):
    SCHEMA.validate(inventory)
    for group in ('stock','tools'):
        ids=[v['id'] for v in inventory[group]]
        if len(ids)!=len(set(ids)):raise ValueError(f'IDs duplicados em {group}')
    for s in inventory['stock']:
        if min(tick(s[k],False) for k in ('width','height','thickness'))<=0:raise ValueError('dimensão de estoque abaixo de 0,1 mm')
    return {'stock_records':len(inventory['stock']),'usable_records':sum(s['status']=='usable' for s in inventory['stock']),'tools':len(inventory['tools'])}

def split(r,w,h,k,axis):
    x,y,W,H=r; a=W-w;b=H-h
    if a<0 or b<0 or 0<a<k or 0<b<k:return None
    out=[];cuts=[];loss=0
    if axis=='x':
        if a:
            cuts.append({'axis':'x','parent':mm(r),'at':(x+w)/10,'kerf_mm':k/10});loss+=k*H
            if a>k:out.append(rect(x+w+k,y,a-k,H))
        if b:
            cuts.append({'axis':'y','parent':mm(rect(x,y,w,H)),'at':(y+h)/10,'kerf_mm':k/10});loss+=k*w
            if b>k:out.append(rect(x,y+h+k,w,b-k))
    else:
        if b:
            cuts.append({'axis':'y','parent':mm(r),'at':(y+h)/10,'kerf_mm':k/10});loss+=k*W
            if b>k:out.append(rect(x,y+h+k,W,b-k))
        if a:
            cuts.append({'axis':'x','parent':mm(rect(x,y,W,h)),'at':(x+w)/10,'kerf_mm':k/10});loss+=k*h
            if a>k:out.append(rect(x+w+k,y,a-k,h))
    assert area(r)==w*h+loss+sum(map(area,out))
    return out,cuts,loss

def requirements(project,assignments,allowance):
    from project_cli import check
    shapes=check(project)
    if not isinstance(assignments,dict) or set(assignments)!=set(p['id'] for p in project['parts']):raise ValueError('atribuir material e veio a todas as peças')
    out=[]
    for p,(solid,_) in zip(project['parts'],shapes):
        a=assignments[p['id']]
        if not isinstance(a,dict) or set(a)!={'material','grain','rotate'} or not isinstance(a['material'],str) or not a['material'].strip() or a['grain'] not in ('a','b','none') or type(a['rotate']) is not bool:raise ValueError('atribuição inválida')
        blank=p.get('blank')
        if blank is None:raise ValueError(f"{p['id']}: bruto não declarado; não inferir de perfil de extrusão")
        A,B,T=blank
        if A*B*T+max(1e-5,solid.Volume()*1e-8)<solid.Volume():raise ValueError(f"{p['id']}: volume bruto inferior ao sólido")
        out.append(dict(id=p['id'],name=p['name'],a=tick(A+2*allowance),b=tick(B+2*allowance),t=Decimal(str(T)),**a))
    return out

def plan_cut(project,inventory,assignments,kerf=3,margin=5,allowance=0,thickness_tolerance=0):
    validate_inventory(inventory)
    k=tick(kerf);m=tick(margin);tick(allowance);tick(thickness_tolerance)
    tol=Decimal(str(thickness_tolerance));parts=requirements(project,assignments,allowance)
    stock=[]
    for s in inventory['stock']:
        if s['status']!='usable':continue
        W=tick(s['width'],False);H=tick(s['height'],False)
        if W<=2*m or H<=2*m:continue
        stock.append(dict(meta=s,outer=rect(0,0,W,H),free=[rect(m,m,W-2*m,H-2*m)],placements=[],cuts=[],kerf=0))
    def run(order):
        states=copy.deepcopy(stock);missing=[]
        for p in order:
            candidates=[]
            for i,s in enumerate(states):
                q=s['meta']
                if q['material']!=p['material'] or abs(Decimal(str(q['thickness']))-p['t'])>tol:continue
                for j,r in enumerate(s['free']):
                    for rotated in ([False,True] if p['rotate'] else [False]):
                        # A maps to x unrotated and y rotated. Grain-free parts may use any grain.
                        g=('y' if rotated else 'x') if p['grain']=='a' else ('x' if rotated else 'y')
                        if p['grain']!='none' and q['grain']!=g:continue
                        w,h=(p['b'],p['a']) if rotated else (p['a'],p['b'])
                        for axis in ('x','y'):
                            sp=split(r,w,h,k,axis)
                            if sp is None:continue
                            free,cuts,loss=sp
                            score=(not bool(s['placements']),area(r)-w*h,loss,-max([area(f) for f in free] or [0]),q['id'],j,rotated,axis)
                            candidates.append((score,i,j,rotated,w,h,sp))
            if not candidates:missing.append({'id':p['id'],'name':p['name'],'blank_mm':mm([p['a'],p['b']]),'material':p['material'],'reason':'sem espaço compatível na heurística'});continue
            _,i,j,rotated,w,h,(free,cuts,loss)=min(candidates,key=lambda x:x[0]);s=states[i];x,y,_,_=s['free'].pop(j)
            s['placements'].append(dict(id=p['id'],name=p['name'],rect_mm=mm(rect(x,y,w,h)),rotated=rotated,grain=p['grain']))
            s['free'].extend(free);s['cuts'].extend(cuts);s['kerf']+=loss
        used=[s for s in states if s['placements']];placed_area=sum(sum(round(a['rect_mm'][2]*10)*round(a['rect_mm'][3]*10) for a in s['placements']) for s in used)
        score=(len(missing),-placed_area,len(used),sum(area(s['outer']) for s in used),sum(s['kerf'] for s in used))
        return score,used,missing
    orders=[sorted(parts,key=lambda p:(-p['a']*p['b'],p['id'])),sorted(parts,key=lambda p:(-max(p['a'],p['b']),-min(p['a'],p['b']),p['id'])),sorted(parts,key=lambda p:(-min(p['a'],p['b']),-max(p['a'],p['b']),p['id']))]
    _,used,missing=min((run(o) for o in orders),key=lambda r:r[0]);boards=[]
    for s in used:
        gross=area(s['outer']);usable=(s['outer'][2]-2*m)*(s['outer'][3]-2*m);pa=sum(round(p['rect_mm'][2]*10)*round(p['rect_mm'][3]*10) for p in s['placements']);rest=sum(map(area,s['free']))
        assert pa+rest+s['kerf']==usable
        boards.append(dict(id=s['meta']['id'],size_mm=mm(s['outer'][2:]),material=s['meta']['material'],thickness_mm=s['meta']['thickness'],grain=s['meta']['grain'],placements=s['placements'],cuts=s['cuts'],remainders_mm=[mm(r) for r in s['free']],gross_mm2=gross/100,parts_mm2=pa/100,kerf_mm2=s['kerf']/100,margin_mm2=(gross-usable)/100,remainder_mm2=rest/100))
    total=sum(b['gross_mm2'] for b in boards);used_area=sum(b['parts_mm2'] for b in boards)
    from connections import fingerprint
    return dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),inventory_revision=inventory['revision'],settings={'kerf_mm':k/10,'margin_mm':m/10,'allowance_per_edge_mm':allowance,'thickness_tolerance_mm':thickness_tolerance,'grid_mm':0.1},boards=boards,unplaced=missing,placed=len(parts)-len(missing),required=len(parts),utilization_percent=round(100*used_area/total,2) if total else None,limitations=['heurística guilhotinada, não ótimo global','brutos declarados/estimados: conferir geometria e usinagem','margens reservadas, sequência de esquadrejamento não especificada','sobras candidatas, confirmar condição após corte','estoque não debitado','sem validação de segurança, fixação ou resistência'])

def compare_alternatives(alternatives,inventory,settings=None):
    if not isinstance(alternatives,list) or not 1<=len(alternatives)<=12:raise ValueError('forneça 1–12 alternativas')
    settings=settings or {};results=[];seen=set()
    for a in alternatives:
        if set(a)!={'label','project','assignments'} or not isinstance(a['label'],str) or not a['label'].strip() or a['label'] in seen:raise ValueError('alternativa inválida ou repetida')
        seen.add(a['label']);p=plan_cut(a['project'],inventory,a['assignments'],**settings)
        results.append(dict(label=a['label'],plan=p))
    # Só comparar alternativas previamente aceitáveis pelo usuário; nenhuma substituição automática.
    results.sort(key=lambda x:(len(x['plan']['unplaced']),-x['plan']['placed']/x['plan']['required'],len(x['plan']['boards']),sum(b['gross_mm2'] for b in x['plan']['boards']),-(x['plan']['utilization_percent'] or 0),x['label']))
    return {'ranked':results,'selection':'triagem pelo atendimento das peças, número de placas e área consumida; não aprova requisitos funcionais'}

def assess_processes(inventory,processes):
    validate_inventory(inventory)
    if not isinstance(processes,list) or len(processes)>50 or any(not isinstance(x,str) or not x.strip() for x in processes):raise ValueError('lista de processos inválida')
    return {'processes':[{'process':p,'available_tool_ids':[t['id'] for t in inventory['tools'] if t['status']=='available' and p in t['processes']], 'inspect_tool_ids':[t['id'] for t in inventory['tools'] if t['status']=='inspect' and p in t['processes']]} for p in dict.fromkeys(processes)],'limitations':'cadastro declaratório; confirmar ferramenta, capacidade, estado, gabaritos e segurança antes da fabricação'}
