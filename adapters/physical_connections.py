"""0.8.2 — explicit rectangular cleats and straight through holes; no strength rating."""
import copy, math, json
from pathlib import Path
from connections import planar_contacts, fingerprint, review_connections


def positive(v):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0<v<=10000: raise ValueError('dimensão positiva necessária')
    return v


def model_connections(project, expected_revision, cleats, holes=None, available_tools=None):
    """New freeform revision; explicit cleat coordinates, not an automatic joint solver.
    Holes: local (u,v) center and diameter for a flat panel; not a screw pilot specification.
    """
    from project_cli import check, modify_project
    check(project)
    if project['revision']!=expected_revision: raise ValueError('conflito de revisão')
    if project['kind']!='freeform': raise ValueError('somente projeto livre; converter explicitamente antes')
    holes=[] if holes is None else holes
    if not isinstance(cleats,list) or not isinstance(holes,list) or not cleats and not holes: raise ValueError('forneça operações explícitas')
    p=copy.deepcopy(project); ids={x['id']:x for x in p['parts']}; initial={tuple(c['parts']) for c in planar_contacts(project)}
    records={}; supports=[]; machining=[]
    for c in cleats:
        if set(c)!={'id','parts','origin','size','rationale'}: raise ValueError('campos do sarrafo inválidos')
        pair=c['parts']; key=tuple(sorted(pair))
        if len(pair)!=2 or key not in initial or c['id'] in ids or not isinstance(c['rationale'],str) or not c['rationale'].strip(): raise ValueError('interface ou ID inválido')
        if len(c['origin'])!=3 or len(c['size'])!=3: raise ValueError('origem/tamanho XYZ inválido')
        if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in c['origin']): raise ValueError('origem inválida')
        x,y,z=map(positive,c['size']); dims=[x,y,z]
        # Longest direction is length; rectangular stock section must be square in this increment.
        length_axis=max(range(3),key=lambda i:dims[i]); sec=[dims[i] for i in range(3) if i!=length_axis]
        if abs(sec[0]-sec[1])>1e-8: raise ValueError('sarrafo de seção quadrada obrigatório')
        # Keep local profile in XY with vertical extrusion; blank is physical length x section x section.
        a=dict(id=c['id'],name='Sarrafo '+c['id'],profile=[[0,0],[x,0],[x,y],[0,y]],thickness=z,origin=c['origin'],u=[1,0,0],normal=[0,0,1],blank=[dims[length_axis],sec[0],sec[1]],note='Sarrafo de seção quadrada; bruto orientado pelo comprimento, DXF representa apenas perfil de extrusão.')
        p['parts'].append(a);ids[c['id']]=a
        if key not in records:records[key]=dict(parts=list(key),method='cleat',rationale=c['rationale'],reinforcements=[])
        records[key]['reinforcements'].append(c['id']); supports.append(dict(id=c['id'],parts=list(key),length_mm=dims[length_axis],section_mm=sec,origin=c['origin'],size=c['size']))
    for h in holes:
        if set(h)!={'part','center','diameter','purpose'} or h['part'] not in ids or h['purpose'] not in ('clearance','test'): raise ValueError('furação inválida')
        a=ids[h['part']]; d=positive(h['diameter']); center=h['center']
        if len(center)!=2 or any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in center): raise ValueError('centro inválido')
        if not a.get('blank') or abs(a['blank'][2]-a['thickness'])>1e-7: raise ValueError('furo passante somente em painel plano de espessura física igual à extrusão')
        a.setdefault('holes',[]).append([*center,d/2]);machining.append(dict(**h,depth_mm=a['thickness'],status='geometria nominal; fixador e pré-furo não especificados'))
    result=modify_project(project,expected_revision,{'parts':p['parts']}); contacts=planar_contacts(result); known={tuple(c['parts']):c['area_mm2'] for c in contacts}
    for s in supports:
        areas=[known.get(tuple(sorted([s['id'],part])),0) for part in s['parts']]
        if min(areas)<=1e-5: raise ValueError('sarrafo não toca ambos os painéis: '+s['id'])
        # Reject unwanted contacts with other members: a separate deliberate interface is required.
        other=[k for k in known if s['id'] in k and next(v for v in k if v!=s['id']) not in s['parts']]
        if other: raise ValueError('contato adicional não declarado: '+str(other))
        s['contact_areas_mm2']=areas
    report=review_connections(result,list(records.values()),available_tools)
    return dict(project=result,source_sha256=fingerprint(project),project_sha256=fingerprint(result),reinforcements=supports,through_holes=machining,connection_report=report,limitations=['sarrafos ortogonais de seção quadrada, coordenadas explícitas','furo passante não é pré-furo cego nem dimensionamento de parafuso','sem modelo de ferragem, trajetória de montagem, resistência ou aprovação física'])


def plan_cleat_stock(model_result, stock_lengths, kerf=3, end_margin=5, end_allowance=2):
    """Separate length-only plan for purchased square-section stock of exact section.
    stock_lengths: list of {id,section_mm,length_mm}; no debit, no guaranteed optimum.
    """
    from fabrication import tick
    from project_cli import check
    project=model_result['project'];check(project)
    if fingerprint(project)!=model_result['project_sha256']:raise ValueError('modelo alterado')
    if not isinstance(stock_lengths,list):raise ValueError('estoque inválido')
    k=tick(kerf); m=tick(end_margin); a=tick(end_allowance)
    ids=set(); stock=[]
    for s in stock_lengths:
        if set(s)!={'id','section_mm','length_mm'} or not isinstance(s['id'],str) or not s['id'] or s['id'] in ids:raise ValueError('registro linear inválido')
        ids.add(s['id']); sec=positive(s['section_mm']); L=tick(positive(s['length_mm']),False)
        stock.append(dict(id=s['id'],section_mm=sec,length_mm=L/10,remaining=max(0,L-2*m),cuts=[]))
    parts={p['id']:p for p in project['parts']}; seen=set(); pending=[]
    for r in sorted(model_result['reinforcements'],key=lambda x:(-x['length_mm'],x['id'])):
        id=r['id'];p=parts.get(id);L,sec=positive(r['length_mm']),positive(r['section_mm'][0]);
        if id in seen or not p or p['blank']!=[L,sec,sec]:raise ValueError('sarrafo divergente do modelo')
        seen.add(id);length=tick(L)+2*a
        options=[s for s in stock if s['section_mm']==sec and s['remaining']>=length+k]
        if not options:pending.append(id);continue
        s=min(options,key=lambda s:(s['remaining']-length-k,s['id']));start=round(s['length_mm']*10)-m-s['remaining'];s['cuts'].append(dict(id=id,nominal_mm=L,blank_mm=length/10,start_mm=start/10,kerf_mm=k/10));s['remaining']-=length+k
    for s in stock:s['remaining_mm']=s.pop('remaining')/10
    return dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),settings=dict(kerf_mm=k/10,end_margin_mm=m/10,allowance_per_end_mm=a/10),stock=stock,unplaced=pending,placed=len(seen)-len(pending),required=len(seen),limitations=['seção comprada pronta e medida; margens reservadas em ambas as extremidades','um kerf reservado após cada peça; heurística conservadora, não ótimo global','estoque não debitado, confirmar defeitos, apoio e método de corte'])
