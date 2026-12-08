"""Practical and technical views of the same native fabrication revision."""
from pathlib import Path
import json,math,tempfile,os,hashlib
from html import escape
from collections import Counter
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,Image
from pypdf import PdfReader,PdfWriter
from pypdf.errors import PdfReadError
from connections import fingerprint
from project_brief import readiness,compare_revisions,digest
from print_templates import export_print_templates,drilling_map,require
from builder_layout import STOCK_WORD, consolidate_pending,cut_steps,cut_method,tracing_rows,angles_in_project,curved_parts,export_angle_templates,fmt_mm,fmt_dims,plain,technical_sections,MOMENTS,FIELD_PT,STATUS_PT

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write_json(p,x):Path(p).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False))
def load(p):return json.loads(Path(p).read_text())
def number(x):return type(x) in (int,float) and math.isfinite(x) and x>=0

CHILD_TASKS=dict(measure='conferir medida com trena',mark='marcar posições',hand_sand='lixar manualmente',apply_glue='aplicar adesivo adequado',paint='pintar peça apoiada',sort_parts='organizar peças seguras')

def child_activity(value,family):
    if isinstance(value,str):
        require(value in ('none','choose_colors','draw_ideas','identify_shapes','observe_from_safe_distance') and (family or value=='none'),'atividade infantil inválida')
        return dict(none='nenhuma tarefa',choose_colors='escolher cores',draw_ideas='desenhar ideias',identify_shapes='identificar formas seguras',observe_from_safe_distance='observar a distância segura')[value]
    require(family and isinstance(value,dict) and set(value)=={'task','age_basis','supervision','material_basis','risk','control','check'} and value['task'] in CHILD_TASKS and all(isinstance(value[k],str) and value[k].strip() for k in value if k!='task'),'atividade prática exige avaliação específica, material e supervisão')
    return CHILD_TASKS[value['task']]+' (proposta a confirmar pelo adulto). '+ '; '.join(value[k] for k in ('age_basis','supervision','material_basis','risk','control','check'))

def review_execution_plan(stages,plan=None,family=False):
    """Only explicit estimates; no invented prices/durations or child operations."""
    plan=plan or {};require(isinstance(plan,dict) and set(plan)<={'purchases','steps','difficulty','basis'},'planejamento inválido')
    purchases=plan.get('purchases',[]);steps=plan.get('steps',[]);require(isinstance(purchases,list) and isinstance(steps,list),'listas de compras e atividades')
    for x in purchases:
        require(isinstance(x,dict) and set(x)=={'item','quantity','unit','unit_price_brl','basis'} and all(isinstance(x[k],str) and x[k].strip() for k in ('item','unit','basis')) and number(x['quantity']) and x['quantity']>0 and (x['unit_price_brl'] is None or number(x['unit_price_brl'])),'compra inválida')
    indices=[]
    for x in steps:
        require(isinstance(x,dict) and set(x)=={'stage','minutes','basis','adult','child'} and type(x['stage']) is int and 1<=x['stage']<=len(stages) and x['stage'] not in indices and (x['minutes'] is None or number(x['minutes'])) and all(isinstance(x[k],str) and x[k].strip() for k in ('basis','adult')),'etapa prática inválida');indices.append(x['stage'])
        child_activity(x['child'],family)
    require(plan.get('difficulty','unknown') in ('unknown','beginner','intermediate','advanced'),'dificuldade inválida')
    require(isinstance(plan.get('basis','não informado'),str) and plan.get('basis','não informado').strip(),'base de estimativa')
    return dict(purchases=purchases,steps=steps,difficulty=plan.get('difficulty','unknown'),basis=plan.get('basis','não informado'),priced_subtotal_brl=round(sum(x['quantity']*x['unit_price_brl'] for x in purchases if x['unit_price_brl'] is not None),2) if any(x['unit_price_brl'] is not None for x in purchases) else None,unpriced_items=[x['item'] for x in purchases if x['unit_price_brl'] is None],minutes_known=sum(x['minutes'] for x in steps if x['minutes'] is not None) if any(x['minutes'] is not None for x in steps) else None,missing_execution_stages=sorted(set(range(1,len(stages)+1))-set(indices)),missing_time_stages=[i for i in range(1,len(stages)+1) if not any(x['stage']==i and x['minutes'] is not None for x in steps)],limitations=['subtotal parcial de itens declarados; não é orçamento completo','tempo parcial sem cura/espera/deslocamento se não registrados']+(['Atividades infantis são propostas por tarefa e material, a confirmar pelo adulto. Corte, furação, ferramentas elétricas, peças instáveis e ensaios de carga permanecem com adulto.'] if family else []))

def _consistent(project,book,construction,report):
    if report is None:return
    specs={x['part']:x['specification'] for x in report['materials']}
    require(set(specs)==set(book['assignments']) and all(s is not None and book['assignments'][k]['material']==s['material'] for k,s in specs.items()),'materiais do caderno divergem ou estão incompletos')
    require(book.get('hardware_result')==construction.get('hardware_result'),'ferragens do caderno divergem')
    old=report.get('legacy_connection_report');require(old is not None,'conexões ainda sem tradução fiel para manual legado; revisar')
    def key(r):return (tuple(sorted(r['parts'])),r['method'],r['rationale'],tuple(sorted(r.get('reinforcements',[]))))
    expected=sorted(key(x) for x in old['contacts'] if x.get('method'))
    require(sorted(key(x) for x in book.get('records') or [])==expected,'conexões do caderno divergem')

def pdf(path,title,project,story):
    styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='TitleX',fontName='Helvetica-Bold',fontSize=23,leading=27,textColor=HexColor('#193e3c'),spaceAfter=15));styles.add(ParagraphStyle(name='HeadX',fontName='Helvetica-Bold',fontSize=15,leading=19,spaceBefore=12,spaceAfter=7,keepWithNext=True,textColor=HexColor('#193e3c')));styles.add(ParagraphStyle(name='SubX',fontName='Helvetica-Bold',fontSize=11,leading=14,spaceBefore=6,spaceAfter=3,keepWithNext=True,textColor=HexColor('#2f5b55')));styles.add(ParagraphStyle(name='BodyX',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=6));styles.add(ParagraphStyle(name='SmallX',parent=styles['BodyX'],fontSize=8,leading=11))
    p=lambda s,sty='BodyX':Paragraph(escape(str(s)),styles[sty]);flow=[p(title,'TitleX')]
    for x in story:
        if isinstance(x,tuple):flow.append(p(x[1],x[0]))
        elif isinstance(x,str):flow.append(p(x))
        else:flow.append(x)
    def footer(c,d):c.setFont('Helvetica',8);c.setFillColor(HexColor('#52645f'));c.drawString(40,22,f"{project['project_id']} R{project['revision']:03d} | Estudo - não liberado");c.drawRightString(A4[0]-40,22,str(d.page))
    SimpleDocTemplate(str(path),pagesize=A4,leftMargin=40,rightMargin=40,topMargin=40,bottomMargin=40).build(flow,onFirstPage=footer,onLaterPages=footer)

def flat(x,prefix=''):
    if isinstance(x,dict):
        for k,v in x.items():yield from flat(v,prefix+'.'+k if prefix else k)
    elif isinstance(x,list):
        if all(not isinstance(v,(dict,list)) for v in x):yield f'{prefix}: '+', '.join(map(str,x))
        else:
            for i,v in enumerate(x,1):yield from flat(v,f'{prefix} [{i}]')
    else:yield f'{prefix}: {x if x is not None else "não informado"}'

def practical_actions(con,tech,legacy_pending):
    """Group repeated input requests; preserve full details in the technical annex."""
    groups={};actions=[]
    if con is None:actions.append('Definir materiais, uniões e controles de ajuste desta revisão.')
    else:
        for row in con['materials']:
            for issue in row['issues']:groups.setdefault(issue,[]).append(row['part'])
        for row in con['contacts']:
            for issue in row['issues']:groups.setdefault(issue,[]).append(' / '.join(row['parts']))
        actions += [', '.join(ids)+': '+issue for issue,ids in groups.items()]
        if con['undecided']:actions.append('Definir união: '+ '; '.join(' / '.join(x) for x in con['undecided']))
        # Preserve blockers outside the already grouped materials/contact issues.
        grouped={pid+': '+issue for issue,ids in groups.items() for pid in ids}
        grouped.update('/'.join(x['parts'])+': '+i for x in con['contacts'] for i in x['issues'])
        actions += [x for x in con['blockers'] if x not in grouped and not x.endswith(': decisão ausente')]
    if tech is None:actions.append('Executar triagem técnica da geometria e dos usos previstos.')
    else:
        risks=tech['safety']['risks'];pending_ids={x['id'] for x in risks if x['status'] in ('pending','proposed')}
        actions += ['Verificar: '+x['verification'] for x in risks if x['id'] in pending_ids]
        actions += [x for x in tech['blockers'] if not any(x.startswith(k+':') for k in pending_ids)]
    actions += legacy_pending
    return list(dict.fromkeys(actions))

def _audit_builder_documents(project,directory):
    from fabrication_book import audit_fabrication_book
    d=Path(directory);r=load(d/'manifesto.json');checks={}
    checks['revision']=r['project_sha256']==fingerprint(project) and r['revision']==project['revision'] and r['project_id']==project['project_id']
    actual={p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file() and p!=d/'manifesto.json'};checks['files']=actual==set(r['files']) and all((d/k).resolve().is_relative_to(d.resolve()) and not (d/k).is_symlink() and (d/k).is_file() and sha(d/k)==v for k,v in r['files'].items())
    checks['required']=all((d/k).is_file() for k in ('caderno-construtor.pdf','anexo-tecnico.pdf','mapa-furacao.pdf','99-dados/entradas.json','99-dados/revisao.json','caderno-integrado/manifesto.json','moldes/moldes.json'))
    checks['legacy']=audit_fabrication_book(project,d/'caderno-integrado')['document_integrity']
    inp=load(d/'99-dados/entradas.json');t=load(d/'moldes/moldes.json');ids=[p['id'] for p in project['parts']];expected=ids if inp['template_ids'] is None else inp['template_ids']
    checks['inputs']=inp['project']==project and inp['brief']['project_id']==project['project_id'] and r['fabrication_released'] is False
    registry=inp.get('requirements')
    if registry is None:checks['requirements']=r.get('requirements_sha256') is None
    else:
        from requirements_registry import review_requirements
        checks['requirements']=review_requirements(registry,inp['brief'],project['revision'],project)['consistent'] and digest(registry)==r.get('requirements_sha256')
        from project_continuity import audit_project_package
        source=audit_project_package(d/'retomada'/f"{project['project_id']}-R{project['revision']:03d}-fonte")
        checks['requirements']=checks['requirements'] and source['integrity'] and source['manifest']['requirements_sha256']==digest(registry) and source['manifest']['project_sha256']==fingerprint(project)
    evidence=inp.get('evidence_context')
    revision=load(d/'99-dados/revisao.json')
    checks['evidence_context']=evidence==r.get('evidence_context')==revision.get('evidence_context')
    previous=inp.get('corrective_previous');cycle=revision.get('corrective_cycle')
    if previous is None:checks['corrective_cycle']=cycle is None
    else:
        from corrective_cycle import review_corrective_cycle
        fresh=review_corrective_cycle(inp['brief'],previous,dict(project=project,construction=inp['construction'],technical=inp['technical']),evidence)
        checks['corrective_cycle']=cycle==fresh
    rows=t['parts'];selected=[p['id'] for p in rows]
    regions=inp.get('template_regions') or {}
    checks['templates']=t['project_sha256']==fingerprint(project) and selected==expected==r['template_ids'] and len(set(selected))==len(selected) and bool(selected) and set(selected)<=set(ids) and set(regions)<=set(selected) and all(p['file']==p['id']+'.pdf' and p.get('region_mm')==regions.get(p['id']) and len(PdfReader(d/'moldes'/p['file']).pages)==p['pages'] and sha(d/'moldes'/p['file'])==t['files'][p['file']] for p in rows) and r['template_pages']==sum(p['pages'] for p in rows)
    checks['trail']=(d/'trilha-da-crianca.pdf').is_file()==bool((inp.get('book') or {}).get('family',False))
    required_pdfs={'caderno-construtor.pdf','anexo-tecnico.pdf','mapa-furacao.pdf'}
    checks['pdf_pages']=set(r['pages'])==required_pdfs and all(type(n) is int and n>0 and len(PdfReader(d/k).pages)==n for k,n in r['pages'].items())
    return dict(checks=checks,document_integrity=all(checks.values()),fabrication_released=False)

def audit_builder_documents(project,directory):
    try:return _audit_builder_documents(project,directory)
    except (OSError,ValueError,KeyError,TypeError,IndexError,PdfReadError) as e:return dict(document_integrity=False,checks={},error=str(e),fabrication_released=False)

def renumber(w,project):
    from pdf_layout import renumber_pages
    renumber_pages(w,project)

def export_builder_documents(project,brief,book,root,construction=None,technical=None,execution_plan=None,previous_project=None,template_ids=None,overlap=15,evidence_context=None,corrective_previous=None,requirements=None,template_regions=None,guide_offset_mm=None):
    from project_cli import verify_project
    from fabrication_book import export_fabrication_book
    from construction_design import review_construction
    from structural_checks import review_technical
    import shutil
    from corrective_cycle import evidence_context as validate_context
    context=validate_context(evidence_context)
    require(guide_offset_mm is None or (number(guide_offset_mm) and 0<guide_offset_mm<300),'afastamento da régua-guia (mm) inválido')
    # Peças curvas são traçadas por molde 1:1: entram na seleção de moldes mesmo sem pedido explícito.
    if template_ids is not None:template_ids=list(template_ids)+[x for x in curved_parts(project) if x not in template_ids]
    registry=None
    if requirements is not None:
        from requirements_registry import review_requirements
        registry=review_requirements(requirements,brief,project['revision'],project);require(registry['consistent'],'requisitos contradizem o brief')
    cycle=None
    if corrective_previous is not None:
        from corrective_cycle import review_corrective_cycle
        require(construction is not None and technical is not None,'ciclo exige entradas construtivas e técnicas atuais')
        if previous_project is not None:require(previous_project==corrective_previous.get('project'),'históricos da documentação e do ciclo divergem')
        previous_project=corrective_previous.get('project')
        cycle=review_corrective_cycle(brief,corrective_previous,dict(project=project,construction=construction,technical=technical),context)
    g=readiness(brief,project,verify_project(project));require(g['maturity']=='M2','requisitos/envelope/geom. não confirmados')
    require(isinstance(book,dict) and not {'project','root'}&set(book),'entradas do caderno inválidas')
    book=dict(book);confirmed_tools=brief['fields']['tools']['value'];require(book.get('available_tools') is None or set(book['available_tools'])==set(confirmed_tools),'ferramentas do caderno divergem do brief');book['available_tools']=confirmed_tools
    con=review_construction(brief,project,**construction) if construction is not None else None;_consistent(project,book,construction,con)
    tech=review_technical(brief,project,construction=construction,**technical) if technical is not None else None
    if con:g['maturity']=con['maturity']
    if previous_project is not None:verify_project(previous_project)
    history=compare_revisions(previous_project,project) if previous_project is not None else None
    plan=review_execution_plan(book['stages'],execution_plan,book.get('family',False));root=Path(root);root.mkdir(parents=True,exist_ok=True);dest=root/f"{project['project_id']}-R{project['revision']:03d}-construtor"
    if dest.exists():raise FileExistsError('entrega já existe; preservar revisão')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
      tmp=Path(tmp);out=tmp/'entrega';out.mkdir();data=out/'99-dados';data.mkdir()
      old=export_fabrication_book(project=project,root=tmp,**book);shutil.move(old['directory'],out/'caderno-integrado');base=out/'caderno-integrado'
      tpl=export_print_templates(project,tmp,template_ids,overlap,template_regions);shutil.move(tpl['directory'],out/'moldes')
      gab=export_angle_templates(angles_in_project(project),out/'gabaritos') if angles_in_project(project) else []
      blocks=list(old['pending']);blocks+=['especificação construtiva não fornecida'] if con is None else con['blockers'];blocks+=['triagem técnica não fornecida'] if tech is None else tech['blockers'];blocks=list(dict.fromkeys(blocks))
      headings=lambda x:('HeadX',x); small=lambda x:('SmallX',x)
      # front matter for builder; use the existing native chapters, not copied stale PDF.
      from PIL import Image as PILImage
      with PILImage.open(base/'vistas/principal.png') as im: iw,ih=im.size
      sc=min(480/iw,280/ih);hero=Image(str(base/'vistas/principal.png'),width=iw*sc,height=ih*sc)
      stock_label={'hypothetical':'hipotético (não confirmado)','measured':'informado como medido','purchase_quote':'informado por cotação'}[old['stock_basis']]
      difficulty={'unknown':'não estimada','beginner':'iniciante','intermediate':'intermediária','advanced':'avançada'}[plan['difficulty']]
      s=[f"{book.get('title') or project['project_id']} | R{project['revision']:03d}",f"Maturidade {g['maturity']} — ESTUDO, NÃO LIBERADO PARA FABRICAÇÃO",hero,'Acabamento simulado a partir do CAD. Consulte as vistas e fichas para medidas.',headings('Como consultar'), 'Preparação e decisões · vistas · materiais e cortes · montagem. Anexo técnico e moldes em arquivos separados.',PageBreak(),headings('Antes de começar'),f"{old['allocated']}/{old['parts']} componentes alocados. Estoque: {stock_label}.", 'Confirme materiais, ferramentas, fixações e condições de segurança. Consulte os bloqueios do anexo técnico antes de cortar.',headings('Ferramentas confirmadas no brief'),', '.join(brief['fields']['tools']['value']) or 'Nenhuma informada',headings('Compras e tempo'),f"Dificuldade declarada: {difficulty}. Base: {plan['basis']}"]
      if context['kind']=='synthetic':s[0:0]=[headings('CASO SINTÉTICO DE DESENVOLVIMENTO'),context['basis'],'Confirmações do brief são simuladas; não descrevem estoque, ferramentas ou aprovação do usuário.']
      purpose=brief['fields']['purpose']['value'];insert=s.index(headings('Como consultar'))
      usage=brief['fields'].get('use_profile',{}).get('value')
      s[insert:insert]=[headings('O que este projeto deve fazer'),str(purpose)]+([str(usage['basis'])] if usage else [])+([x['id']+' — '+x['text'] for x in registry['entries'] if x['status']=='active'] if registry else [])
      if history:s += [headings('O que mudou nesta revisão'),f"R{history['from_revision']:03d} → R{history['to_revision']:03d}; adicionadas: {', '.join(history['added']) or 'nenhuma'}; removidas: {', '.join(history['removed']) or 'nenhuma'}",*[x['id']+': '+', '.join(x['fields']) for x in history['changed']]]
      if cycle:
        changes=[f"{x['part']} · {x['field']}: {x['before']} → {x['after']}" for x in cycle['geometry_changes']]
        # Put the actual change beside its verification, before detailed instructions.
        insert=s.index(headings('Antes de começar'))
        s[insert:insert]=[headings('Correções verificadas nesta revisão'),*[x if len(x)<=220 else x[:200]+' (valores completos no anexo)' for x in changes],
                         *[f"{x['title']}: pendentes antes {', '.join(x['before_pending']) or 'nenhum'}; agora {', '.join(x['after_pending']) or 'nenhum'}. {x['scope']}" for x in cycle['checks']],
                         'Comparação computacional; ensaios físicos e bloqueios de materiais permanecem pendentes.']
        s += [headings('Efeito das alterações'),f"Massa calculada: {cycle['impact']['mass_kg']['before']:.3f} → {cycle['impact']['mass_kg']['after']:.3f} kg; pior margem estática: {cycle['impact']['worst_static_margin_mm']['before']:.2f} → {cycle['impact']['worst_static_margin_mm']['after']:.2f} mm.",cycle['impact']['basis'],'Rigidez não calculada por este comparativo.']
      if blocks:
        # Pendências agrupadas por momento (comprar, cortar, usar); o detalhe completo fica no anexo técnico.
        idx=s.index(headings('Ferramentas confirmadas no brief'));grouped=consolidate_pending(practical_actions(con,tech,old['pending']))
        block=[headings('O que falta resolver')]
        for moment in MOMENTS:
            if grouped['lines'][moment]:block += [('SubX',moment.capitalize()),*grouped['lines'][moment]]
        if grouped['hidden']:block.append(small(f"Mais {grouped['hidden']} grupos de pendências no anexo técnico."))
        s[idx:idx]=block
      if context['kind']=='synthetic':s=[headings('Ferramentas declaradas no cenário simulado') if x==headings('Ferramentas confirmadas no brief') else x for x in s]
      for x in plan['purchases']:s.append(f"{x['item']} | {x['quantity']:g} {x['unit']} | preço unitário: {'não informado' if x['unit_price_brl'] is None else 'R$ %.2f'%x['unit_price_brl']} | {x['basis']}")
      s += [f"Subtotal de itens precificados: {plan['priced_subtotal_brl'] if plan['priced_subtotal_brl'] is not None else 'não calculado'} BRL; não é orçamento total.",f"Tempo parcial conhecido: {plan['minutes_known'] if plan['minutes_known'] is not None else 'não estimado'} min. Etapas sem tempo: {', '.join(map(str,plan['missing_time_stages'])) or 'nenhuma'}. Etapas sem planejamento prático: {', '.join(map(str,plan['missing_execution_stages'])) or 'nenhuma'}.",headings('Montagem e participação familiar' if book.get('family',False) else 'Plano de montagem')]
      adults={x['adult'] for x in plan['steps']};same=len(adults)==1 and len(plan['steps'])>1
      if same:s.append('Em todas as etapas, o adulto faz: '+next(iter(adults))+'.')
      # Tarefas iguais da criança são descritas uma vez, com a lista de etapas.
      kids={}
      for x in plan['steps']:
        if book.get('family',False):kids.setdefault(child_activity(x['child'],True),[]).append(x['stage'])
      for text,stages_ in kids.items():s.append(f"Criança, etapas {', '.join(map(str,stages_))}: {text}")
      for x in plan['steps']:
        if not same or x['minutes'] is not None:
          lead='' if same else 'adulto — '+x['adult']+'. '
          s.append(f"Etapa {x['stage']}: {lead}Tempo: {x['minutes'] if x['minutes'] is not None else 'não estimado'} min.")
      bases={x['basis'] for x in plan['steps']}
      if bases:s.append(small('Base dos tempos: '+'; '.join(sorted(bases))))
      # Corte e traçagem: o iniciante precisa destes passos antes da montagem.
      matplan=json.loads((base/'99-dados/materiais.json').read_text(encoding='utf-8'));sheet=matplan.get('sheet_plan')
      margin=(book.get('cut_settings') or {}).get('margin',5)
      from project_brief import normalize_tools
      tnorm=normalize_tools(brief['fields'].get('tools',{}).get('value') or []);saws=tnorm['saws']
      stock=brief['fields'].get('stock',{}).get('value') or [];cut_by='supplier' if stock and all(x['cut_by']=='supplier' for x in stock) else 'self'
      method=cut_method(saws,cut_by,tnorm['tools']);kinds={x['kind'] for x in stock};word=STOCK_WORD[kinds.pop()] if len(kinds)==1 else ('Chapa' if not kinds else 'Peça bruta');cuts=cut_steps(sheet,margin,guide_offset_mm,method,word)
      if cuts:
        intro='Peça à madeireira os cortes abaixo, na ordem; confira as medidas das peças ao receber.' if method=='supplier' else 'Siga a ordem: cada corte atravessa o retalho inteiro (corte guilhotinado), como no plano de corte. A lâmina passa sempre do lado da sobra, sem invadir a medida marcada. Corte e furação só pelo adulto, com a peça presa nos cavaletes ou na bancada.'
        s += [headings('Lista de cortes para a madeireira' if method=='supplier' else 'Como cortar'),intro]
        s += [x['text'] for x in cuts]
      s += [headings('Folhas de traçagem'),'Medidas de oficina arredondadas a 0,5 mm, a partir da borda esquerda e da base de cada peça, como no perfil das fichas. Marque com lápis e esquadro antes de cortar.']
      from connections import planar_contacts,fit_on_assembly_candidates
      curved=set(curved_parts(project))
      # Só entre painéis planos: peça redonda (roda, disco) não define vão a medir.
      fits={x['part']:ok[0] for x in fit_on_assembly_candidates(planar_contacts(project)) if x['part'] not in curved for ok in [[q for q in x['pairs'] if not set(q['between'])&curved]] if ok}
      for p in project['parts']:
        t=tracing_rows(p);s.append(('SubX',f"{t['part']} — {t['name']}: bruto {t['blank']} mm"+(' (seção: espessura física no terceiro valor)' if t['section'] else '')))
        if p['id'] in fits:s.append(f"Cortar depois de montar as peças vizinhas: medir o vão real entre {' e '.join(fits[p['id']]['between'])} e ajustar a medida ({fits[p['id']]['axis'].upper()}).")
        if t['outline']:s.append('Contorno, pontos em sequência (esquerda; base): '+' → '.join(t['outline']))
        if t['template_note']:s.append(t['template_note'])
        s += t['cutouts']+t['holes']
      angles=angles_in_project(project)
      if angles:s += [headings('Cortes inclinados'),'Ângulos encontrados no projeto: '+', '.join(str(a).replace('.',',')+'°' for a in angles)+'. Use os gabaritos de ângulo (pasta gabaritos) para marcar a peça ou regular a sapata da serra; teste num retalho antes.']
      s+=plan['limitations'];s += [headings('Moldes e fichas'),'Moldes separados por peça, A4 a 100%. Medir 100 mm horizontal e 50 mm vertical em cada folha. Alinhar cruzes com mesmas coordenadas e sobrepor folhas. Perfil nominal, não compensar corte sem verificar tolerâncias. Fichas no caderno integrado; furos no mapa separado.']
      if con:
        for material in con['materials']:
            spec=material['specification']
            if spec and spec['cut_mode']=='fit_on_assembly':s += [material['part']+f": medir e cortar na montagem; reserva declarada {spec['allowance_mm']:g} mm. Conferir a medida após apresentar os painéis reais."]
        s.append(headings('Como conectar as peças'))
        for x in con['contacts']:
            d=x['decision'];s += [f"{' / '.join(x['parts'])} — {dict(glue='colagem',cleat='reforço com sarrafo',screw='parafuso',dowel='cavilha',contact_only='contato livre',angled='encontro inclinado')[d['method']]}: {d['procedure']}",f"Conferência: {d['inspection']}; ferramentas: {', '.join(d['tools'])}"]+[small(i) for i in x['issues']]
            if d['method'] in ('glue','cleat'):s.append('Preparação: '+d['spec']['surface_preparation']+'; prensagem: '+d['spec']['pressing']+'; cura: '+d['spec']['cure'])
      front=tmp/'pratico.pdf';pdf(front,'Caderno do construtor',project,s)
      w=PdfWriter();w.append(str(front),outline_item='Preparação e decisões',import_outline=False)
      orig=PdfReader(base/'caderno.pdf');chap=old['chapters'];require(len(chap)>=5,'capítulos incompletos')
      for i in range(3):w.append(orig,pages=(chap[i][1]-1,chap[i+1][1]-1),outline_item=chap[i][0],import_outline=False)
      renumber(w,project);w.write(str(out/'caderno-construtor.pdf'));w.close()
      # Full provenance and plain language summary; raw numeric results also JSON.
      allgroups=consolidate_pending(blocks,limit=10**6);blk=[]
      for moment in MOMENTS:
        if allgroups['lines'][moment]:blk += [('SubX',moment.capitalize()),*[small(x) for x in allgroups['lines'][moment]]]
      s=[f"Maturidade {g['maturity']}; integridade documental não é aprovação.",headings('Bloqueios e ações'),f"{allgroups['raw']} registros agrupados em {allgroups['groups']} ações.",*blk,headings('Requisitos e origem')]
      for k,v in brief['fields'].items():s.append(f"{FIELD_PT.get(k,k)} ({STATUS_PT.get(v['status'],v['status'])}): {plain(v['value'])}. Base: {v['basis']}")
      s += [headings('Histórico de revisões')]+([f"R{history['from_revision']:03d} → R{history['to_revision']:03d}: adicionadas {', '.join(history['added']) or 'nenhuma'}; removidas {', '.join(history['removed']) or 'nenhuma'}; alteradas "+('; '.join(x['id']+' ('+', '.join(x['fields'])+')' for x in history['changed']) or 'nenhuma')] if history else ['Revisão anterior não fornecida; histórico não inferido.'])
      if con:
        s += [headings('Especificações e tolerâncias')]
        for x in con['materials']:
            sp=x['specification'];s.append(small(x['part']+': '+(f"{sp['material']} ({sp['source_kind']}), espessura real {sp['actual_thickness_mm'] if sp['actual_thickness_mm'] is not None else 'não medida'}, corte {'na montagem' if sp['cut_mode']=='fit_on_assembly' else 'fixo'}" if sp else 'sem especificação')+(' — pendências: '+'; '.join(x['issues']) if x['issues'] else '')))
        for x in con['contacts']:s.append(small(' / '.join(x['parts'])+': '+x['decision']['method']+(' — pendências: '+'; '.join(x['issues']) if x['issues'] else '')))
        for x in con['fit_checks']:s.append(small(f"{x['id']} ({', '.join(x['parts'])}): {'dentro' if x['within_limits'] else 'fora'} da faixa; medição: {x['measurement_step']}"))
      if tech:
        s += technical_sections(tech)
      if cycle:
        s += [headings('Ciclo corretivo — alterações e verificações')]
        s += [small(f"{x['part']} | {x['field']} | antes: {x['before']} | depois: {x['after']}") for x in cycle['geometry_changes']]
        for x in cycle['checks']:s += [x['title'],*list(flat(x))]
        s += cycle['limitations']
      s += [headings('Referências e rastreabilidade'),f"SHA-256 CAD: {fingerprint(project)}",'Entradas, registros completos e hashes em 99-dados. Referências de conceito e pesquisa também no caderno integrado.']
      s[0:0]=[f"Origem da evidência: {context['kind']}",context['basis']]
      annex=tmp/'tecnico.pdf';pdf(annex,'Anexo técnico',project,s);w=PdfWriter();w.append(str(annex),outline_item='Requisitos e verificações',import_outline=False);w.append(orig,pages=(chap[3][1]-1,chap[4][1]-1),outline_item='Referências e verificações do caderno',import_outline=False);renumber(w,project);w.write(str(out/'anexo-tecnico.pdf'));w.close()
      s=[f"Origem da evidência: {context['kind']}. {context['basis']}",'Referência: face A = início da extrusão; B = final. Coordenadas locais u/v; no molde A espelhar em u. Para furo passante A/B, entrada e eixo tabelados a partir de A. Furos laterais exigem referência XYZ e gabarito específico. Profundidades nominais; confirme procedimento e limites de furação.']
      for p in project['parts']:
        s += [headings(p['id']+' — '+p['name']),small(f"Origem XYZ {p['origin']}; u {p['u']}; normal {p['normal']}")];rs=drilling_map(p)
        if not rs:s.append('Nenhuma furação modelada.')
        for r in rs:s.append(f"{r['id']} | face {r['face']} | Ø {r['diameter_mm']:g} mm | profundidade {r['depth_mm']:g} mm | u/v {r['local_uv_mm']} | entrada XYZ {r['entry_xyz_mm']} | eixo {r['axis_xyz']}")
      pdf(out/'mapa-furacao.pdf','Mapa de furação',project,s)
      if book.get('family',False):
        from steam_trail import build_trail,export_trail_pdf
        export_trail_pdf(build_trail(project,brief,tech),out/'trilha-da-crianca.pdf',f"{book.get('title') or project['project_id']} | R{project['revision']:03d}")
      if requirements is not None:
        from project_continuity import export_project_package
        export_project_package(project,brief,requirements,out/'retomada')
      write_json(data/'entradas.json',dict(project=project,brief=brief,book=book,construction=construction,technical=technical,execution_plan=execution_plan,previous_project=previous_project,template_ids=template_ids,overlap=overlap,evidence_context=context,corrective_previous=corrective_previous,requirements=requirements,template_regions=template_regions));write_json(data/'revisao.json',dict(maturity=g,construction=con,technical=tech,history=history,execution_plan=plan,blockers=blocks,fabrication_released=False,evidence_context=context,corrective_cycle=cycle))
      r=dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),maturity=g['maturity'],evidence_context=context,requirements_sha256=digest(requirements) if requirements is not None else None,template_ids=[x['id'] for x in tpl['parts']],pages={k:len(PdfReader(out/k).pages) for k in ('caderno-construtor.pdf','anexo-tecnico.pdf','mapa-furacao.pdf')},template_pages=sum(x['pages'] for x in tpl['parts']),blockers=blocks,fabrication_released=False,files={p.relative_to(out).as_posix():sha(p) for p in out.rglob('*') if p.is_file()});write_json(out/'manifesto.json',r);audit=audit_builder_documents(project,out);require(audit['document_integrity'],'auditoria dos documentos falhou');os.replace(out,dest)
    return dict(directory=str(dest),**r,audit=audit)
