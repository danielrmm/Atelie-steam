"""0.8.1: auditoria de contatos planares e descrição explícita das uniões.
Não dimensiona fixações, não gera automaticamente reforços nem libera fabricação.
"""
import hashlib, json, itertools, math, re
from pathlib import Path

METHODS={
 'glue': {'title':'Colagem direta de topo','tools':['esquadro','grampos'],'materials':['cola PVA para madeira'], 'steps':['Faça montagem a seco e confira o contato entre as superfícies.','Aplique a cola conforme o fabricante; mantenha o esquadro e prense pelo tempo indicado.','Após a cura, inspecione folgas e teste a união em retalho.'], 'limits':'Contato estreito de borda; resistência depende do material e da colagem.'},
 'cleat': {'title':'Sarrafo interno colado','tools':['serra','esquadro','grampos'],'materials':['sarrafo de madeira','cola PVA para madeira'], 'steps':['Corte e ajuste o sarrafo; teste a posição sem cola.','Aplique cola nas duas faces de contato com os painéis.','Mantenha o ângulo com esquadro e grampos; aguarde a cura e inspecione.'], 'limits':'Dimensionar e modelar o reforço, conferir acesso e interferências; não presumir resistência.'},
 'screw': {'title':'União com parafusos','tools':['furadeira','parafusadeira','esquadro','grampos'],'materials':['parafusos adequados ao material'], 'steps':['Confira material, espessura e comprimento do fixador; nenhuma ponta pode sair.','Marque e faça pré-furos adequados, com limitador de profundidade quando necessário.','Prenda as peças, parafuse com torque moderado e inspecione rachaduras e pontas.'], 'limits':'Não especifica diâmetro, comprimento, espaçamento ou capacidade do parafuso.'},
 'angled': {'title':'Encontro inclinado a detalhar','tools':['serra com capacidade angular confirmada','esquadro','grampos'],'materials':['cola PVA para madeira','reforço a definir'], 'steps':['Confira o ângulo e faça amostra em retalho.','Teste a montagem a seco, inclusive acesso para prensagem.','Defina o reforço e o adesivo antes da fabricação.'], 'limits':'Não é solução de fixação definitiva; chanfros, tolerâncias e reforços ainda a definir.'},
 'contact_only': {'title':'Contato sem fixação nesta interface','tools':[],'materials':[],'steps':['Confirme como cada peça será sustentada ou fixada em outra interface.'], 'limits':'Não demonstra estabilidade nem dispensa a verificação das demais uniões.'}
}

def fingerprint(project):
    return hashlib.sha256(json.dumps(project,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

THIN_EDGE_MM=15

def contact_type(normal,parts):
    """Por peça: 'face' (contato na face da chapa), 'edge' (topo/borda) ou 'section' (peça modelada por seção).
    Topo de chapa fina recebendo parafuso é a união mais fraca de marcenaria de iniciante."""
    out={}
    for pid,p in sorted(parts.items()):
        blank=p.get('blank') or [];physical=blank[2] if len(blank)==3 else p['thickness']
        if abs(physical-p['thickness'])>1e-6:out[pid]=dict(surface='section',thickness_mm=physical);continue
        dot=abs(sum(a*b for a,b in zip(normal,p['normal'])))
        out[pid]=dict(surface='face' if dot>0.999 else 'edge' if dot<1e-3 else 'oblique',thickness_mm=physical)
    return out

def thin_edges(contact):
    """Peças cujo topo fino participa do contato (alvo de parafuso fraco)."""
    return sorted(pid for pid,v in contact.get('contact_type',{}).items() if v['surface']=='edge' and v['thickness_mm']<=THIN_EDGE_MM)

def fit_on_assembly_candidates(contacts):
    """Peças cujo topo encosta em dois painéis opostos (pisos, divisórias, rodapés): cortar após medir o vão real."""
    sides={}
    for c in contacts:
        a,b=c['parts'];n=c.get('normal_from_first')
        if not n:continue
        for pid,other,sign in ((a,b,1),(b,a,-1)):
            if c['contact_type'][pid]['surface']=='edge' and c['contact_type'][other]['surface']=='face':sides.setdefault(pid,[]).append((other,[sign*v for v in n]))
    out=[]
    for pid,rows in sorted(sides.items()):
        pairs=[dict(between=sorted([o1,o2]),axis='xyz'[max(range(3),key=lambda k:abs(n1[k]))]) for i,(o1,n1) in enumerate(rows) for o2,n2 in rows[i+1:] if sum(x*y for x,y in zip(n1,n2))<-0.999]
        if pairs:out.append(dict(part=pid,pairs=sorted(pairs,key=lambda x:(x['axis'],x['between']))))
    return out

def planar_contacts(project):
    from project_cli import check
    shapes=check(project); rows=[]
    for (p,(a,_)),(q,(b,_)) in itertools.combinations(zip(project['parts'],shapes),2):
        ab=a.BoundingBox();bb=b.BoundingBox()
        if any(getattr(ab,axis+'max')<getattr(bb,axis+'min')-1e-6 or getattr(bb,axis+'max')<getattr(ab,axis+'min')-1e-6 for axis in ('x','y','z')):continue
        patches=[];normal=None
        for f in a.Faces():
            if f.geomType()!='PLANE':continue
            n=f.normalAt()
            for g in b.Faces():
                if g.geomType()!='PLANE' or n.dot(g.normalAt())>-.99999999 or abs((g.Center()-f.Center()).dot(n))>1e-6:continue
                ar=sum(face.Area() for face in f.intersect(g).Faces())
                if ar>1e-5:patches.append(ar);normal=normal or n.toTuple()
        if patches:
            rows.append({'parts':sorted([p['id'],q['id']]),'area_mm2':round(sum(patches),6),'patches':len(patches),'contact_type':contact_type(normal,{p['id']:p,q['id']:q}),'normal_from_first':[round(v,6) for v in normal]})
    return sorted(rows,key=lambda x:x['parts'])

def review_connections(project, records=None, available_tools=None):
    contacts=planar_contacts(project); records=[] if records is None else records; available_tools=[] if available_tools is None else available_tools
    if not isinstance(records,list) or not isinstance(available_tools,list) or any(not isinstance(x,str) or not x.strip() for x in available_tools):raise ValueError('registros/ferramentas inválidos')
    from project_brief import normalize_tools
    available_tools=normalize_tools(available_tools)['tools'] if available_tools else []
    known={tuple(c['parts']):c for c in contacts}; declared={}; ids={p['id'] for p in project['parts']}
    for r in records:
        if not isinstance(r,dict) or set(r)-{'parts','method','rationale','reinforcements'} or not {'parts','method','rationale'}<=set(r):raise ValueError('registro incompleto ou campo desconhecido')
        ps=r['parts']; method=r['method']; rationale=r['rationale']; supports=r.get('reinforcements',[])
        if not isinstance(ps,list) or len(ps)!=2 or any(not isinstance(x,str) for x in ps) or ps[0]==ps[1] or not isinstance(method,str) or method not in METHODS or not isinstance(rationale,str) or not rationale.strip() or len(rationale)>1000:raise ValueError('união inválida')
        key=tuple(sorted(ps))
        if key not in known or key in declared:raise ValueError('contato planar inexistente ou duplicado: '+str(key))
        if not isinstance(supports,list) or any(not isinstance(x,str) or x not in ids or x in key for x in supports) or len(set(supports))!=len(supports) or (supports and method!='cleat'):raise ValueError('reforço inválido')
        for s in supports:
            if any(tuple(sorted([s,p])) not in known for p in key):raise ValueError('reforço não toca os dois componentes')
        declared[key]=dict(method=method,rationale=rationale,reinforcements=supports)
    rows=[]
    for c in contacts:
        r=declared.get(tuple(c['parts'])); row=dict(c)
        if r is None:row.update(method=None,status='sem decisão',missing_tools=[],limitations=['definir função e conexão'])
        else:
            spec=METHODS[r['method']]; missing=sorted(set(spec['tools'])-set(available_tools)); limits=[spec['limits']]
            if r['method']=='cleat' and not r['reinforcements']:limits.append('sarrafo não modelado; falta incluir no CAD e no plano de corte')
            edges=thin_edges(c);alerts=[]
            if r['method'] in ('screw','glue') and edges:alerts.append('face_edge_thin: '+('parafuso entra' if r['method']=='screw' else 'cola depende')+' no topo de '+', '.join(f"{e} ({c['contact_type'][e]['thickness_mm']:g} mm)" for e in edges)+'; risco de rachar/soltar. Alternativa: sarrafo (cleat) colado e parafusado pela face')
            row.update(r,status='proposta preliminar',missing_tools=missing,limitations=limits,alerts=alerts)
        rows.append(row)
    touched={p for c in contacts for p in c['parts']}
    return dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),contacts=rows,contact_count=len(rows),reviewed_count=len(declared),unreviewed_count=len(rows)-len(declared),thin_edge_alerts=[' / '.join(r['parts'])+': '+a for r in rows for a in r.get('alerts',[])],isolated_parts=sorted(ids-touched),available_tools=available_tools,status='preliminar',limitations=['somente contato planar nominal por área; não identifica juntas com folga, linhas, pontos ou superfícies curvas','contato não significa que a interface precise de fixação','não valida adesão, resistência, montagem ou segurança; propostas não liberam fabricação'])

def audit_delivery(project, cut_plan=None, connection_report=None, hardware_result=None, hardware_required=False):
    from project_cli import check
    check(project); digest=fingerprint(project); ids={p['id'] for p in project['parts']}; checks={}
    def current(x):return isinstance(x,dict) and x.get('project_id')==project['project_id'] and x.get('revision')==project['revision'] and x.get('project_sha256')==digest
    checks['plano_corte_atual']=current(cut_plan)
    assigned=[]
    if checks['plano_corte_atual']:
        assigned=[p['id'] for b in cut_plan.get('boards',[]) for p in b.get('placements',[])]
    checks['todas_pecas_alocadas']=checks['plano_corte_atual'] and len(assigned)==len(ids) and set(assigned)==ids and not cut_plan.get('unplaced')
    checks['conexoes_atualizadas']=current(connection_report)
    expected={tuple(c['parts']) for c in planar_contacts(project)}
    reviewed=[tuple(c['parts']) for c in connection_report.get('contacts',[]) if c.get('method') in METHODS] if checks['conexoes_atualizadas'] else []
    checks['contatos_com_decisao']=checks['conexoes_atualizadas'] and set(reviewed)==expected and len(reviewed)==len(expected)
    if hardware_required or hardware_result is not None or any(p.get('bores') for p in project['parts']):
        checks['ferragens_atualizadas']=False
        if isinstance(hardware_result,dict):
            from hardware import model_hardware
            try:
                src=hardware_result['source_project']; fresh=model_hardware(src,src['revision'],hardware_result['hardware'])
                checks['ferragens_atualizadas']=fresh==hardware_result and fresh['project']==project
            except (KeyError,TypeError,ValueError):pass
    return dict(project_id=project['project_id'],revision=project['revision'],project_sha256=digest,checks=checks,pending=[k for k,v in checks.items() if not v],status='preliminar',limitations=['confere identidade, revisão e cobertura; não revalida arquivo de corte ou prova execução','fichas, montagem, render, fixadores e segurança exigem revisão própria','não libera fabricação'])
