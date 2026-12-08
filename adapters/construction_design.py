"""0.9.1b: decision and fit checks, not structural design or release."""
import json, math, copy, re
from pathlib import Path
from project_brief import require, txt, positive, digest, validate_brief, readiness, normalize_tools
from connections import thin_edges, fit_on_assembly_candidates, fingerprint, planar_contacts, review_connections
from project_cli import check, verify_project

def num(x):return type(x) in (int,float) and math.isfinite(x)
def nonneg(x):return num(x) and x>=0

def load_material_catalog():
    return json.loads(Path(__file__).with_name('material_catalog.json').read_text(encoding='utf-8'))

def validate_material_catalog(catalog):
    require(isinstance(catalog,dict) and catalog.get('schema_version')=='1.0' and isinstance(catalog.get('items'),list),'catálogo inválido')
    out={}
    for item in catalog['items']:
        require(isinstance(item,dict) and all(txt(item.get(k)) for k in ('id','kind','label','manufacturer','source','basis')),'item de catálogo sem identificação/origem')
        require(item['id'] not in out and item['source'].startswith('https://'),'ID duplicado ou fonte não HTTPS')
        require(item.get('availability') in ('unconfirmed','quoted','measured'),'disponibilidade inválida')
        kind=item['kind'];require(kind in ('sheet','bar','screw','dowel','adhesive'),'tipo desconhecido')
        if kind in ('sheet','bar'):
            require(txt(item.get('material')) and isinstance(item.get('nominal_mm'),list) and len(item['nominal_mm'])==3 and all(positive(x) for x in item['nominal_mm']),'dimensões do estoque inválidas')
        if kind in ('screw','dowel'):require(positive(item.get('diameter_mm')) and positive(item.get('length_mm')),'diâmetro/comprimento inválidos')
        if kind=='adhesive':require(positive(item.get('pack_g')),'massa da embalagem inválida')
        out[item['id']]=item
    return out

def search_material_catalog(kind=None, material=None, thickness_mm=None,catalog=None):
    rows=validate_material_catalog(load_material_catalog() if catalog is None else catalog)
    if thickness_mm is not None:require(positive(thickness_mm),'espessura inválida')
    return dict(items=[x for x in rows.values() if (kind is None or x['kind']==kind) and (material is None or x.get('material','').casefold()==material.casefold()) and (thickness_mm is None or x['kind'] in ('sheet','bar') and abs(x['nominal_mm'][2]-thickness_mm)<1e-8)],limitations=['catálogo nominal; confirmar preço, estoque, espessura real, propriedades e indicação de uso','não representa qualificação estrutural ou aprovação de segurança'])

def tolerance_stack(terms,limits):
    """Signed independent worst-case intervals, not statistical tolerance."""
    require(isinstance(terms,list) and terms and isinstance(limits,list) and len(limits)==2 and all(num(x) for x in limits) and limits[0]<=limits[1],'intervalo admissível inválido')
    lo=hi=nom=0.;ids=set()
    for t in terms:
        require(isinstance(t,dict) and set(t)=={'id','nominal','minus','plus','sign','basis'} and txt(t['id']) and t['id'] not in ids and txt(t['basis']) and nonneg(t['nominal']) and nonneg(t['minus']) and nonneg(t['plus']) and t['minus']<=t['nominal'] and type(t['sign']) is int and t['sign'] in (-1,1),'termo de tolerância inválido')
        ids.add(t['id']);a,b=t['nominal']-t['minus'],t['nominal']+t['plus'];s=t['sign'];nom+=s*t['nominal'];lo+=min(s*a,s*b);hi+=max(s*a,s*b)
    return dict(nominal_mm=round(nom,9),min_mm=round(lo,9),max_mm=round(hi,9),limits_mm=limits,within_limits=lo>=limits[0]-1e-9 and hi<=limits[1]+1e-9,method='pior caso de intervalos independentes; não modela deformação/umidade')

def select_screw_candidates(catalog,first_mm,receiving_mm,first_tol_mm,receiving_tol_mm,engagement_min_mm,tip_reserve_mm,diameter_mm,length_tol_mm,basis):
    """Screen only lengths. CAD, installation specs and strength remain separate."""
    require(all(positive(x) for x in (first_mm,receiving_mm,engagement_min_mm,tip_reserve_mm,diameter_mm)) and all(nonneg(x) for x in (first_tol_mm,receiving_tol_mm,length_tol_mm)) and first_tol_mm<first_mm and receiving_tol_mm<receiving_mm and txt(basis),'parâmetros ou base de dimensionamento inválidos')
    rows=[]
    for i in validate_material_catalog(catalog).values():
        if i['kind']!='screw' or abs(i['diameter_mm']-diameter_mm)>1e-8:continue
        L=i['length_mm'];require(length_tol_mm<L,'tolerância maior que fixador')
        engage=L-length_tol_mm-first_mm-first_tol_mm;reserve=receiving_mm-receiving_tol_mm-(L+length_tol_mm-first_mm+first_tol_mm)
        rows.append(dict(item_id=i['id'],length_mm=L,engagement_min_mm=round(engage,6),tip_reserve_min_mm=round(reserve,6),length_compatible=engage>=engagement_min_mm-1e-9 and reserve>=tip_reserve_mm-1e-9,availability=i['availability']))
    return dict(candidates=sorted(rows,key=lambda x:(not x['length_compatible'],x['length_mm'])),basis=basis,limitations=['triagem dimensional de cabeça saliente, comprimento sob cabeça; confirmar convenção do fabricante','mínimos fornecidos pelo projeto, não resistência calculada','não valida diâmetro, rosca, pré-furo, borda, acesso ou cabeça'])

def review_construction(brief,project,materials,decisions,fit_checks=None,catalog=None,hardware_result=None):
    """Recompute CAD and actual nominal contacts; audit explicit construction specification."""
    catalog=load_material_catalog() if catalog is None else catalog;items=validate_material_catalog(catalog)
    check(project);v=verify_project(project);m=readiness(brief,project,v);require(project['project_id']==brief['project_id'],'brief de outro projeto')
    ids={p['id']:p for p in project['parts']};contacts={tuple(c['parts']):c for c in planar_contacts(project)}
    require(isinstance(materials,dict) and set(materials)<=set(ids) and isinstance(decisions,list),'materiais/decisões inválidos')
    blocks=[];mat=[];coverage={};tools=set(normalize_tools(brief['fields'].get('tools',{}).get('value') or [])['tools'])
    for pid,p in ids.items():
        r=materials.get(pid);issues=[]
        if r is None:issues.append('definir material e origem')
        else:
            require(isinstance(r,dict) and set(r)=={'material','source_kind','basis','catalog_id','stock_status','actual_thickness_mm','thickness_tol_mm','cut_mode','allowance_mm'},'especificação de material incompleta')
            require(txt(r['material']) and txt(r['basis']) and r['source_kind'] in ('measured','catalog','assumption') and r['stock_status'] in ('measured','quoted','unconfirmed') and r['cut_mode'] in ('fixed','fit_on_assembly') and nonneg(r['allowance_mm']) and nonneg(r['thickness_tol_mm']),'dados de material inválidos')
            if r['actual_thickness_mm'] is not None:require(positive(r['actual_thickness_mm']),'espessura real inválida')
            blank=p.get('blank');
            if blank is None:issues.append('bruto não definido no CAD')
            if r['catalog_id'] is not None:
                require(r['catalog_id'] in items,'material ausente do catálogo');item=items[r['catalog_id']];require(item['kind'] in ('sheet','bar') and item['material'].casefold()==r['material'].casefold(),'material de catálogo incompatível')
                if blank and abs(item['nominal_mm'][2]-blank[2])>1e-8:issues.append('espessura nominal comercial difere do bruto CAD')
            elif r['source_kind']=='catalog':issues.append('identificar produto de catálogo')
            if r['source_kind']=='assumption' or r['stock_status']=='unconfirmed':issues.append('confirmar material/compra ou estoque real')
            if r['source_kind']=='measured' and (r['stock_status']!='measured' or r['actual_thickness_mm'] is None):issues.append('medição real não registrada')
            if r['actual_thickness_mm'] is None:issues.append('medir espessura real antes de cortar/ajustar')
            elif blank and abs(r['actual_thickness_mm']-blank[2])>r['thickness_tol_mm']+1e-9:issues.append('espessura medida fora da tolerância do CAD; redesenhar')
            if r['cut_mode']=='fit_on_assembly' and r['allowance_mm']<=0:issues.append('definir reserva e medida final após montagem')
        mat.append(dict(part=pid,specification=r,issues=issues));blocks.extend(pid+': '+x for x in issues)
    # Recompute hardware record, not just trust its hash.
    hmap={};h_ok=False
    if hardware_result is not None:
        from hardware import model_hardware
        src=hardware_result['source_project'];fresh=model_hardware(src,src['revision'],hardware_result['hardware'])
        h_ok=fresh==hardware_result and fresh['project']==project
        require(h_ok,'registro de ferragens incompatível com revisão')
        hmap={h['id']:h for h in fresh['hardware']}
    used_h=set();legacy=[];rows=[]
    for d in decisions:
        require(isinstance(d,dict) and set(d)=={'parts','method','function','rationale','tools','procedure','inspection','spec'},'decisão incompleta')
        ps=d['parts'];require(isinstance(ps,list) and len(ps)==2 and all(isinstance(x,str) and x in ids for x in ps) and ps[0]!=ps[1],'par inválido');k=tuple(sorted(ps));require(k in contacts and k not in coverage,'contato inexistente ou repetido')
        method=d['method'];require(method in ('glue','cleat','screw','dowel','contact_only','angled') and all(txt(d[x]) for x in ('function','rationale','procedure','inspection')) and isinstance(d['tools'],list) and all(txt(x) for x in d['tools']) and isinstance(d['spec'],dict),'método ou descrição inválida')
        sp=d['spec'];issues=[];rein=[];fixed=False
        minimum={'glue':{'esquadro','grampos'},'cleat':{'esquadro','grampos','serra'},'screw':{'furadeira','parafusadeira','grampos'},'dowel':{'furadeira','grampos'},'contact_only':set(),'angled':set()}[method]
        missing=sorted((set(d['tools'])|minimum)-tools)
        if missing:issues.append('ferramentas não confirmadas: '+', '.join(missing))
        if method in ('glue','cleat'):
            require(set(sp)=={'adhesive_id','surface_preparation','pressing','cure','reinforcements'},'especificar adesivo, preparação, prensagem e cura')
            require(sp['adhesive_id'] in items and items[sp['adhesive_id']]['kind']=='adhesive' and all(txt(sp[x]) for x in ('surface_preparation','pressing','cure')),'adesivo/procedimento inválido')
            rein=sp['reinforcements'];require(isinstance(rein,list) and len(set(rein))==len(rein) and all(x in ids and x not in k for x in rein),'reforços inválidos')
            if method=='cleat':
                if not rein:issues.append('modelar o reforço')
                for s in rein:
                    require(all(tuple(sorted([s,p])) in contacts for p in k),'reforço não toca as duas peças')
            else:require(not rein,'colagem direta não declara reforços')
            if items[sp['adhesive_id']]['availability']=='unconfirmed':issues.append('confirmar aquisição do adesivo e adequação ao substrato')
            fixed=True
        elif method in ('screw','dowel'):
            require(set(sp)=={'hardware_ids','catalog_id','installation_basis','min_edge_mm','min_spacing_mm','length_convention','tip_reserve_mm'},'especificação de fixador incompleta')
            hs=sp['hardware_ids'];require(isinstance(hs,list) and hs and len(set(hs))==len(hs) and not (set(hs)&used_h) and all(x in hmap for x in hs),'ferragens inexistentes, repetidas ou não modeladas');used_h.update(hs)
            require(sp['catalog_id'] in items and items[sp['catalog_id']]['kind']==method and txt(sp['installation_basis']) and all(positive(sp[x]) for x in ('min_edge_mm','min_spacing_mm','tip_reserve_mm')) and sp['length_convention'] in ('under_head','end_to_end'),'parâmetros de instalação inválidos')
            item=items[sp['catalog_id']]
            require(sp['length_convention']==('under_head' if method=='screw' else 'end_to_end'),'convenção de comprimento incompatível')
            from hardware import vec,unit,cyl,vol,close
            from paineis_livres import build
            base={p['id']:p for p in hardware_result['source_project']['parts']};axes=[]
            for hid in hs:
                h=hmap[hid];require(h['type']==method and tuple(sorted(h['parts']))==k,'fixador de outra interface')
                diam=h['shaft_diameter'] if method=='screw' else h['diameter'];length=h['length'] if method=='screw' else h['embed_a']+h['embed_b'];require(abs(diam-item['diameter_mm'])<1e-8 and abs(length-item['length_mm'])<1e-8,'fixador CAD difere do catálogo')
                require(h['tip_reserve']>=sp['tip_reserve_mm'],'reserva nominal menor que especificada')
                o=vec(h['entry'] if method=='screw' else h['seam']);a=unit(h['axis']);rad=max(sp['min_edge_mm'],(h['clearance_diameter'] if method=='screw' else h['bore_diameter'])/2)
                if method=='screw':segments=[(h['parts'][0],o,a,h['first_depth']),(h['parts'][1],o+a*h['first_depth'],a,h['length']-h['first_depth'])]
                else:segments=[(h['parts'][0],o,-a,h['embed_a']+h['extra_depth']),(h['parts'][1],o,a,h['embed_b']+h['extra_depth'])]
                for pid,start,axis,depth in segments:
                    tube=cyl(start,axis,2*rad,depth);solid=build(base[pid])[0]
                    if not close(vol(solid,tube),tube.Volume()):issues.append(hid+': distância mínima nominal do centro à borda não demonstrada em '+pid)
                # Parallel axes only: nonparallel spacing demands separate geometry analysis.
                for q,b in axes:
                    if abs(a.dot(b))<.999999:issues.append('espaçamento entre eixos não paralelos requer análise específica')
                    elif (o-q).cross(a).Length<sp['min_spacing_mm']-1e-8:issues.append('espaçamento nominal entre fixadores abaixo do critério informado')
                axes.append((o,a))
            if item['availability']=='unconfirmed':issues.append('confirmar aquisição do fixador e dimensões reais')
            issues.append('validar pré-furo, rosca, tolerâncias e instalação em retalho; capacidade de carga não calculada')
            fixed=True
        elif method=='contact_only':
            require(set(sp)=={'supporting_parts','reason'} and isinstance(sp['supporting_parts'],list) and all(x in ids for x in sp['supporting_parts']) and txt(sp['reason']),'apoio livre sem justificativa')
            require(sp['supporting_parts'],'identificar apoio/retensão');issues.append('verificar apoio e retenção no caminho de cargas; contato livre não demonstra sustentação')
        else:issues.append('encontro inclinado não resolvido: definir geometria e técnica')
        coverage[k]=dict(method=method,issues=issues,fixed=fixed);rows.append(dict(**contacts[k],decision=d,issues=issues));blocks.extend('/'.join(k)+': '+x for x in issues)
        legacy.append(dict(parts=list(k),method=method if method!='dowel' else 'contact_only',rationale=d['rationale'],reinforcements=rein))
    for k in sorted(set(contacts)-set(coverage)):blocks.append('/'.join(k)+': decisão ausente')
    # A cleat must have explicit decisions on its two physical contact interfaces.
    for d in decisions:
        if d['method']=='cleat':
            for s in d['spec']['reinforcements']:
                for p in d['parts']:
                    k=tuple(sorted([s,p]));
                    if not coverage.get(k,{}).get('fixed'):blocks.append('/'.join(k)+': reforço sem decisão de ligação física')
    for hid in sorted(set(hmap)-used_h):blocks.append(hid+': ferragem sem vínculo a decisão')
    for pid in sorted(set(ids)-{x for k in contacts for x in k}):
        if len(ids)>1:blocks.append(pid+': peça isolada; verificar folgas, apoio ou conexão não planar')
    fits=[];seen=set()
    for f in fit_checks or []:
        require(isinstance(f,dict) and set(f)=={'id','parts','terms','limits','basis','measurement_step','bindings'} and txt(f['id']) and f['id'] not in seen and isinstance(f['parts'],list) and f['parts'] and all(x in ids for x in f['parts']) and txt(f['basis']) and txt(f['measurement_step']),'controle de tolerância inválido');seen.add(f['id']);res=tolerance_stack(f['terms'],f['limits'])
        require(isinstance(f['bindings'],dict),'vínculos CAD inválidos');terms={t['id']:t for t in f['terms']};bound=set()
        for tid,binding in f['bindings'].items():
            require(tid in terms and isinstance(binding,dict) and set(binding)=={'part','blank_axis'} and binding['part'] in f['parts'] and type(binding['blank_axis']) is int and binding['blank_axis'] in (0,1,2),'vínculo de dimensão inválido')
            pid=binding['part'];axis=binding['blank_axis'];blank=ids[pid].get('blank');require(blank and abs(blank[axis]-terms[tid]['nominal'])<1e-8,'termo de tolerância diverge do bruto CAD: '+pid);bound.add(pid)
        if bound!=set(f['parts']):blocks.append(f['id']+': todas as peças precisam de vínculo dimensional; vão real fora do bruto exige análise adicional')
        fits.append(dict(id=f['id'],parts=f['parts'],basis=f['basis'],measurement_step=f['measurement_step'],bindings=f['bindings'],**res));
        if not res['within_limits']:blocks.append(f['id']+': tolerância acumulada fora da faixa; ajustar/redesenhar')
    for pid,r in materials.items():
        if r['cut_mode']=='fit_on_assembly' and not any(pid in f['parts'] for f in fits):blocks.append(pid+': falta controle de medida em montagem')
    # Every actual contact needs a fit/measurement check, not necessarily a fixed gap.
    for k in sorted(contacts):
        if not any(set(k)<=set(f['parts']) for f in fits):blocks.append('/'.join(k)+': definir controle de ajuste/tolerância')
    blocks=list(dict.fromkeys(blocks));complete=m['maturity']=='M2' and not blocks
    return dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),brief_sha256=digest(brief),catalog_sha256=digest(catalog),inputs_sha256=digest(dict(materials=materials,decisions=decisions,fit_checks=fit_checks or [],hardware_result=hardware_result)),maturity='M3' if complete else m['maturity'],specification_complete=complete,geometry=m,materials=mat,contacts=rows,contact_count=len(contacts),decided_count=len(coverage),undecided=[list(k) for k in sorted(set(contacts)-set(coverage))],fit_checks=fits,hardware_verified=h_ok,blockers=blocks,legacy_connection_report=review_connections(project,legacy,sorted(tools)) if not any(d['method']=='dowel' for d in decisions) else None,fabrication_released=False,limitations=['M3 indica completude declarativa e verificações geométricas de escopo limitado, não resistência/segurança','não verifica dados do fornecedor, capacidade de carga, trajetória, contato não planar ou deformação','critérios de tolerância, instalação e uso precisam de evidência contextual; não são constantes universais'])


def propose_connection_methods(brief,project):
    """Generate candidates and their missing inputs, not automated engineering approval."""
    b=validate_brief(brief);require(b['project_id']==project['project_id'],'brief de outro projeto');contacts=planar_contacts(project);keys={tuple(x['parts']) for x in contacts};parts={p['id']:p for p in project['parts']};tools=set(normalize_tools(brief['fields'].get('tools',{}).get('value') or [])['tools']);rows=[]
    for c in contacts:
        a,b=c['parts'];rein=[]
        for sid,p in parts.items():
            blank=p.get('blank')
            if sid not in (a,b) and blank and abs(blank[1]-blank[2])<1e-8 and all(tuple(sorted([sid,x])) in keys for x in (a,b)):rein.append(sid)
        candidates=[('glue',{'esquadro','grampos'},'Verificar substrato, área útil, adesivo, pressão e cura.'),('screw',{'furadeira','parafusadeira','grampos'},'Definir eixo, material, pré-furo, comprimento, espaçamento e resistência.'),('dowel',{'furadeira','grampos'},'Confirmar gabarito, encaixe, adesivo e profundidade.')]
        if rein:candidates.insert(0,('cleat',{'serra','esquadro','grampos'},'Confirmar função, seção, contato e fixação de cada face do reforço.'))
        result=[dict(method=m,missing_tools=sorted(t-tools),next_decision=reason,reinforcement_candidates=rein if m=='cleat' else []) for m,t,reason in candidates]
        edges=thin_edges(c);ordered=sorted(result,key=lambda x:len(x['missing_tools']))
        if edges:
            ordered=sorted(ordered,key=lambda x:0 if x['method']=='cleat' else 1)
            if not any(x['method']=='cleat' for x in ordered):ordered.insert(0,dict(method='cleat',missing_tools=sorted({'serra','esquadro','grampos'}-tools),next_decision='Modelar sarrafo sob/ao lado da peça de topo fino ('+', '.join(edges)+'), colado e parafusado pela face; incluir no CAD e no plano de corte.',reinforcement_candidates=[]))
        rows.append(dict(**c,candidates=ordered,thin_edge=edges,alert=('face_edge_thin: parafusar no topo de '+', '.join(edges)+' (chapa ≤ 15 mm) é fraco; preferir sarrafo') if edges else None,selection='não automática; comparar função e riscos'))
    return dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),contacts=rows,fit_on_assembly=fit_on_assembly_candidates(contacts),thin_edge_contacts=[' / '.join(r['parts']) for r in rows if r['thin_edge']],limitations=['lista preliminar de técnicas; ordem por ferramentas faltantes não implica viabilidade ou resistência','contato planar; apoios livres e encontros não planares exigem análise própria'])
