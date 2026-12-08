"""Revision-bound construction manual. Explicit order, actual CAD snapshots,
proposed joints and separate hardware. Not a manufacturing approval or motion solver."""
from pathlib import Path
import json, copy, tempfile, os, shutil
from html import escape
from connections import fingerprint, review_connections, METHODS
from builder_layout import fmt_dims

TOOL_PREP={'cut':'serra','drill':'furadeira','sand':'lixa','measure':'esquadro','hold':'grampos'}
HARDWARE_TOOLS={'screw':{'furadeira','parafusadeira','grampos','limitador de profundidade'},'dowel':{'furadeira','gabarito de cavilhas','grampos','limitador de profundidade'},'bracket':{'furadeira','parafusadeira','grampos'}}

def _text(s,limit=700):
    if not isinstance(s,str) or not s.strip() or len(s)>limit:raise ValueError('texto inválido ou excessivo')
    return s.strip()

def review_assembly(project, stages, records=None, available_tools=None, hardware_result=None, connection_report=None, family=False):
    from project_cli import check
    from hardware import model_hardware
    check(project); digest=fingerprint(project); ids={p['id'] for p in project['parts']}; parts={p['id']:p for p in project['parts']}
    if not isinstance(family,bool):raise ValueError('family deve ser booleano')
    available_tools=[] if available_tools is None else available_tools
    report=review_connections(project,records,available_tools)
    if connection_report is not None and connection_report!=report:raise ValueError('relatório de conexões desatualizado ou divergente; recalcular')
    if not isinstance(stages,list) or not 1<=len(stages)<=80:raise ValueError('forneça sequência explícita de 1–80 etapas')
    order={}; rows=[]; accumulated=[]
    for i,s in enumerate(stages,1):
        if not isinstance(s,dict) or set(s)!={'title','add','instruction','check'}:raise ValueError('etapa exige title, add, instruction e check')
        add=s['add'];title=_text(s['title'],90);instruction=_text(s['instruction']);verify=_text(s['check'],400)
        if not isinstance(add,list) or not add or any(not isinstance(x,str) or x not in ids or x in order for x in add) or len(set(add))!=len(add):raise ValueError('peça desconhecida ou repetida na sequência')
        for k in add:order[k]=i
        accumulated.extend(add)
        rows.append(dict(number=i,title=title,add=add[:],present=accumulated[:],instruction=instruction,check=verify,contacts=[],hardware=[],missing_tools=[],pending=[]))
    if set(order)!=ids:raise ValueError('peças omitidas: '+', '.join(sorted(ids-set(order))))
    tools=set(available_tools); planned=[]; blockers=[]; hardware=[]
    if hardware_result is not None:
        src=hardware_result['source_project'];fresh=model_hardware(src,src['revision'],hardware_result['hardware'])
        if fresh!=hardware_result or fresh['project']!=project:raise ValueError('registro de ferragens divergente ou desatualizado')
        for h,b in zip(fresh['hardware'],fresh['purchased_bom']):
            stage=max(order[k] for k in h['parts']);missing=sorted(HARDWARE_TOOLS[h['type']]-tools)
            hardware.append(dict(id=h['id'],type=h['type'],parts=h['parts'],description=b['description'],parameters=h,missing_tools=missing,stage=stage))
            rows[stage-1]['hardware'].append(hardware[-1]);rows[stage-1]['missing_tools'].extend(missing)
    for c in report['contacts']:
        pair=c['parts']; stage=max(order[k] for k in pair+c.get('reinforcements',[]));row=rows[stage-1];method=c['method'];r=copy.deepcopy(c)
        r['stage']=stage;r['hardware_ids']=[h['id'] for h in hardware if set(h['parts'])==set(pair)]
        r['instructions']=METHODS[method]['steps'][:] if method else []
        if method=='cleat' and c.get('reinforcements'):r['instructions'].insert(0,'Posicione '+', '.join(c['reinforcements'])+' nas interfaces com '+ ' e '.join(pair)+'.')
        if not method:row['pending'].append('Definir a união '+ ' / '.join(pair))
        if method=='screw' and not any(h['type']=='screw' and set(h['parts'])==set(pair) for h in hardware):row['pending'].append('Especificar parafuso e pré-furo: '+' / '.join(pair))
        if method=='cleat' and not c.get('reinforcements'):row['pending'].append('Modelar reforço: '+' / '.join(pair))
        if method=='angled':row['pending'].append('Detalhar encontro inclinado: '+' / '.join(pair))
        if c.get('alerts'):row['pending'].append('Topo fino recebendo '+('parafuso' if method=='screw' else 'cola')+', preferir sarrafo: '+' / '.join(pair))
        row['contacts'].append(r);row['missing_tools'].extend(c['missing_tools']);planned.append(r)
    # Report only actual declared availability. No guess about possession of accessories.
    prep=[]
    for p in project['parts']:
        operations=['Conferir bruto, material e dimensões; marcar pelo perfil local.','Cortar com peça presa, testar em retalho; lixar bordas e identificar o ID.']
        req={TOOL_PREP[k] for k in ('cut','sand','measure','hold')}
        if p.get('cutouts'):operations.append(f"{len(p['cutouts'])} recortes internos: prever abertura inicial segura e apoio da peça.");req.add('furadeira')
        if p.get('holes') or p.get('bores'):operations.append('Conferir face, centro, diâmetro e profundidade nas fichas; prender e furar antes de fechar o conjunto.');req.update(['furadeira','limitador de profundidade'])
        if p.get('note'):operations.append(p['note'])
        prep.append(dict(id=p['id'],name=p['name'],blank=p.get('blank'),operations=operations,missing_tools=sorted(req-tools),cutouts=len(p.get('cutouts',[])),holes=len(p.get('holes',[])),bores=p.get('bores',[])))
    for r in rows:
        r['missing_tools']=sorted(set(r['missing_tools']))
        if r['missing_tools']:r['pending'].append('Confirmar ferramentas/acessórios: '+', '.join(r['missing_tools']))
        # A disconnected addition is a planning warning, not evidence of failure.
        if r['number']>1:
            for k in r['add']:
                if not any(k in c['parts'] and set(c['parts'])<=set(r['present']) for c in report['contacts']):r['pending'].append('Sem contato planar com conjunto nesta etapa: '+k)
    if report['isolated_parts']:blockers.append('Peças sem contato planar: '+', '.join(report['isolated_parts']))
    if any(p.get('bores') for p in project['parts']) and hardware_result is None:blockers.append('Furações espaciais existem; finalidade e ferragens precisam ser conferidas.')
    if any(h['type']=='bracket' for h in hardware):blockers.append('Cantoneiras: confirmar catálogo, furos e parafusos de montagem.')
    prep_missing=sorted({x for p in prep for x in p['missing_tools']})
    if prep_missing:blockers.append('Preparação: confirmar '+', '.join(prep_missing))
    blockers.extend('Etapa %02d: %s'%(r['number'],v) for r in rows for v in r['pending'])
    blockers.append('Verificar tolerâncias, fixações, acesso, trajetória, resistência e estabilidade por montagem a seco e ensaio adequado. Não liberar fabricação.')
    return dict(project_id=project['project_id'],revision=project['revision'],project_sha256=digest,status='estudo construtivo; não liberado',parts=len(ids),stages=rows,preparation=prep,contact_count=report['contact_count'],reviewed_count=report['reviewed_count'],unreviewed_count=report['unreviewed_count'],hardware=hardware,available_tools=available_tools,blockers=blockers,family=family,limitations=['ordem explícita proposta; não é trajetória verificada','contatos planares nominais; não certifica resistência','cotas e ferragens nominais; testar em retalhos e confirmar materiais','nenhuma etapa é automaticamente aprovada'])

def _hardware_lines(h):
    p=h['parameters'];k=h['type'];v=lambda a:', '.join(f'{x:g}' for x in a)
    if k=='screw':return [f"{h['id']} · {p['parts'][0]} → {p['parts'][1]}: {h['description']}",f"Entrada XYZ ({v(p['entry'])}) mm; eixo ({v(p['axis'])}); passagem Ø{p['clearance_diameter']:g} × {p['first_depth']:g} mm; pré-furo Ø{p['pilot_diameter']:g} × {p['length']-p['first_depth']:g} mm.", 'Conferir fixador real e broca; prenda as peças, pré-fure com batente, teste em retalho. Não aceite ponta exposta.']
    if k=='dowel':return [f"{h['id']} · {' / '.join(p['parts'])}: {h['description']}",f"Centro na união XYZ ({v(p['seam'])}) mm; eixo ({v(p['axis'])}); lado A no sentido inverso, lado B no sentido positivo; conferir gabarito e profundidade."]
    return [f"{h['id']} · {' / '.join(p['parts'])}: {h['description']}",'Furação da cantoneira não modelada; selecionar ferragem e verificar acesso antes de perfurar.']

def export_assembly_manual(project, stages, root, records=None, available_tools=None, hardware_result=None, connection_report=None, family=False, details=None, include_sheets=True):
    from project_cli import check
    from render_solid import meshes
    from visual_guide import render, board, label, wrap, joint_section, joint_detail, part_sheets
    from connection_guide import diagram
    from hardware_guide import diagram as hardware_diagram
    from PIL import Image
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as PDFImage, PageBreak, Table, TableStyle, KeepTogether
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.colors import HexColor, white
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.enums import TA_LEFT
    r=review_assembly(project,stages,records,available_tools,hardware_result,connection_report,family)
    details=[] if details is None else details
    if not isinstance(details,list) or len(details)>30 or not isinstance(include_sheets,bool):raise ValueError('detalhes ou fichas inválidos')
    root=Path(root);root.mkdir(parents=True,exist_ok=True);dest=root/f"{project['project_id']}-R{project['revision']:03d}-manual"
    if dest.exists():raise FileExistsError('manual já exportado; não sobrescrever')
    shapes=check(project);data=meshes(project);pmap={p['id']:p for p in project['parts']}
    with tempfile.TemporaryDirectory(dir=root) as t:
        d=Path(t); raw=d/'raw.png'; r['details']=[];r['sheets']=[]
        # All section glue marks must match an explicitly proposed glue or reinforced joint.
        allowed=set()
        for s in r['stages']:
            for c in s['contacts']:
                if c['method']=='glue':allowed.add(tuple(sorted(c['parts'])))
                if c['method']=='cleat':
                    for a in c.get('reinforcements',[]):allowed.update(tuple(sorted([a,b])) for b in c['parts'])
        for j,x in enumerate(details,1):
            if set(x)!={'stage','joint'} or not isinstance(x['stage'],int) or not 1<=x['stage']<=len(r['stages']):raise ValueError('detalhe sem etapa válida')
            joint=x['joint'];s=r['stages'][x['stage']-1]
            if not set(joint['parts'])<=set(s['present']) or not set(joint['parts'])&set(s['add']):raise ValueError('detalhe não corresponde às peças da etapa')
            if any(tuple(sorted(pair)) not in allowed for pair in joint.get('glue_pairs',[])):raise ValueError('colagem não declarada no projeto de conexões')
            sec=f'detalhe-{j:02d}-secao.png';info=joint_section(project,shapes,joint,d/sec);rec=dict(stage=x['stage'],section=sec,geometry=info)
            if 'detail_depth' in joint:
                fn=f'detalhe-{j:02d}-3d.png';rec['view']=fn;rec['view_geometry']=joint_detail(project,shapes,joint,d/fn)
            r['details'].append(rec)
        for s in r['stages']:
            add=set(s['add']);subset=[p for p in data if p['id'] in s['present']];mats={p['id']:{'color':'#37977d' if p['id'] in add else '#d6c7ad','finish':'plain'} for p in subset}
            # Two opposing views: disclose pieces hidden in both; no assumed path.
            seen=set();paths=[]
            for cam,name in [((1,-2,1.25),'frente'),((-1,2,1.1),'verso')]:
                rr=render(subset,raw,camera=cam,materials=mats,size=(940,650),mark=True);seen.update(rr['anchors']);im=Image.open(raw).convert('RGB');paths.append((im,rr))
            im,dr=board(f"Etapa {s['number']:02d} | {s['title']}",f"{project['project_id']} · R{project['revision']:03d} · posição final nominal; sem trajetória",2000,1020)
            for idx,(pic,rr) in enumerate(paths):
                x=40+idx*980;im.paste(pic,(x,170));label(dr,(x,128),['Vista A','Vista B'][idx],24,True)
                for k,(px,py) in rr['anchors'].items():
                    if k not in add:continue
                    X=x+px;Y=170+py;dr.rounded_rectangle((X-48,Y-21,X+48,Y+21),radius=5,fill='white',outline='#263b37');label(dr,(X,Y),k,26,True,anchor='mm')
            wrap(dr,(42,850),'Verde: acrescentar '+', '.join(s['add'])+' | Madeira clara: peças de etapas anteriores.',145,24,True)
            hidden=sorted(add-seen);wrap(dr,(42,920),'Peças novas ocultas nas duas vistas: '+(', '.join(hidden) or 'nenhuma')+'. Use as fichas e os detalhes. Ferragens externas não desenhadas.',155,21)
            file=f"etapa-{s['number']:02d}.png";im.save(d/file);s['image']=file;s['hidden_new']=hidden
        if raw.exists():raw.unlink()
        if include_sheets:r['sheets']=[part_sheets(project,p,d) for p in project['parts']]
        styles=getSampleStyleSheet();ink=HexColor('#263b37');green=HexColor('#327a65');mut=HexColor('#52665e')
        styles.add(ParagraphStyle(name='H',fontName='Helvetica-Bold',fontSize=23,leading=27,textColor=ink,spaceAfter=12,keepWithNext=True))
        styles.add(ParagraphStyle(name='Sub',fontName='Helvetica-Bold',fontSize=13,leading=16,textColor=green,spaceBefore=12,spaceAfter=5,keepWithNext=True))
        styles.add(ParagraphStyle(name='T',fontName='Helvetica',fontSize=10.5,leading=14.5,textColor=ink,spaceAfter=6))
        styles.add(ParagraphStyle(name='SmallX',fontName='Helvetica',fontSize=9,leading=12,textColor=mut,spaceAfter=5))
        story=[]
        def txt(v,sty='T'):story.append(Paragraph(escape(str(v)).replace('\n','<br/>'),styles[sty]))
        def head(v):txt(v,'H')
        def sub(v):txt(v,'Sub')
        def page():story.append(PageBreak())
        def pic(path,width=490,maxheight=420):
            with Image.open(path) as im:w,h=im.size
            scale=min(width/w,maxheight/h);story.append(PDFImage(str(path),width=w*scale,height=h*scale));story.append(Spacer(1,8))
        head('Manual construtivo');txt(f"{r['project_id']} | Revisão {r['revision']:03d}",'Sub');txt('ESTUDO PRELIMINAR — NÃO LIBERADO PARA FABRICAÇÃO','Sub');txt(f"{r['parts']} peças de madeira · {len(r['stages'])} etapas · {r['reviewed_count']}/{r['contact_count']} contatos com proposta · {len(r['hardware'])} ferragens nominais.")
        pic(d/r['stages'][-1]['image']);sub('Como usar');txt('Leia a preparação antes de cortar. Consulte a imagem de cada etapa e as conexões correspondentes. Verde identifica peças acrescentadas; as vistas mostram a posição final, não o movimento necessário para inserir a peça. Cotas em mm. Fixadores externos não estão nas imagens de etapas.');sub('Condições antes de começar');txt('Confirme materiais, medidas, grampos, esquadro, proteção e espaço de trabalho. Faça ensaio em retalho e montagem a seco. Nenhum contato nominal comprova resistência ou estabilidade.')
        if family:txt('Adulto: corte, furação, ferramentas elétricas, prensagem, fixação e testes. Participação infantil conforme plano por tarefa, material e supervisão; propostas manuais exigem avaliação do adulto. Sem cola quente, peças pequenas acessíveis ou conjunto instável.','SmallX')
        page();head('01 | Preparar as peças');txt('As dimensões brutas são nominais; conferir tolerância, sentido de corte e espessura física nas fichas. Não cortar apenas pelas imagens. Este manual não incorpora o plano de corte; consultar ou recalcular o plano da mesma revisão antes de comprar madeira.');txt('Ferramentas declaradas: '+(', '.join(r['available_tools']) or 'nenhuma')+'. Ausências são itens a confirmar.');
        txt('Para todas as peças: conferir bruto e material, marcar pelo perfil, prender para cortar, lixar bordas e identificar o ID. Testar em retalho.');
        for p in r['preparation']:
            sub(p['id']+' · '+p['name']);txt('Bruto: '+(fmt_dims(p['blank'])+' mm' if p['blank'] else 'não informado'))
            for s in p['operations'][2:]:txt(s,'SmallX')
            for b in p['bores']:txt('Furo espacial: entrada '+str(b['entry'])+'; eixo '+str(b['axis'])+f"; Ø {b['diameter']:g}; profundidade {b['depth']:g} mm.",'SmallX')
            if p['missing_tools']:txt('Confirmar: '+', '.join(p['missing_tools']),'SmallX')
        for s in r['stages']:
            page();head(f"Montagem {s['number']:02d} | {s['title']}");pic(d/s['image']);sub('Peças acrescentadas');txt('; '.join(k+' — '+pmap[k]['name'] for k in s['add']));sub('Posicionar e verificar');txt(s['instruction']);txt('Conferência: '+s['check']);
            if s['missing_tools']:txt('Ferramentas a confirmar: '+', '.join(s['missing_tools']),'SmallX')
            unresolved=[c for c in s['contacts'] if not c['method']]
            if unresolved:
                sub('Contatos sem decisão de fixação');txt('; '.join(' / '.join(c['parts']) for c in unresolved));txt('Definir a função de cada contato e sua fixação antes de executar. Não aplicar cola ou parafusos por inferência.','SmallX')
            methods=sorted({c['method'] for c in s['contacts'] if c['method']})
            for m in methods:
                sub('Técnica · '+METHODS[m]['title'])
                for c in [c for c in s['contacts'] if c['method']==m]:
                    txt(' / '.join(c['parts'])+(' — reforço '+', '.join(c['reinforcements']) if c.get('reinforcements') else '')+'. '+c['rationale'],'SmallX')
                for i,v in enumerate(METHODS[m]['steps'],1):txt(f'{i}. {v}')
                txt('Limites: '+METHODS[m]['limits'],'SmallX')
                group=[c for c in s['contacts'] if c['method']==m]
                l_shaped=all(sorted(v['surface'] for v in (c.get('contact_type') or {}).values())==['edge','face'] for c in group)
                if m!='contact_only' and l_shaped:story.append(diagram(m));txt('Esquema didático genérico em L, sem escala. Use as dimensões do projeto e confira a união real.','SmallX')
                elif m!='contact_only':txt('Esquema genérico omitido: a geometria desta união (inclinada, de seção ou topo com topo) não corresponde ao esquema em L. Use as vistas CAD desta etapa.','SmallX')
            for h in s['hardware']:
                sub('Fixador '+h['id']);
                for v in _hardware_lines(h):txt(v)
                story.append(hardware_diagram(h['parameters']));txt('Seção didática nominal; conferir ferragem real e tolerâncias.','SmallX')
            for detail in r['details']:
                if detail['stage']!=s['number']:continue
                sub('Detalhe da união no próprio CAD');
                if detail.get('view'):pic(d/detail['view'],maxheight=360)
                pic(d/detail['section'],maxheight=360)
            other=[v for v in s['pending'] if not v.startswith('Definir a união ')]
            if other:
                sub('Outras pendências desta etapa');
                for v in other:txt(v,'SmallX')
        page();head('Verificação e pendências');txt('Não iniciar a fabricação enquanto as decisões relevantes, as ferramentas e a segurança não forem verificadas. Este relatório não avalia trajetória de montagem ou capacidade estrutural.');
        txt(f"{r['unreviewed_count']} contatos sem decisão; veja os pares nas etapas correspondentes.");
        for v in r['blockers']:
            if not v.startswith('Etapa '):txt(v)
        materials=sorted({v for step in r['stages'] for c in step['contacts'] if c['method'] for v in METHODS[c['method']]['materials']})
        sub('Materiais e consumíveis a confirmar');txt('Madeira: consultar brutos e plano de corte da revisão. '+('; '.join(materials) if materials else 'Nenhum consumível de união definido.')+'. Quantidades de adesivo e reforços não inferidas.');
        for h in r['hardware']:txt(h['id']+' · 1 unidade nominal · '+h['description'],'SmallX')
        sub('Inspeção final');txt('Verificar esquadro e nivelamento, folgas e rachaduras, pontas e arestas, cura do adesivo conforme fabricante, estabilidade e adequação ao uso. '+('Adulto realiza os testes antes de permitir brincadeira.' if family else 'Realizar inspeção e ensaios adequados antes do uso previsto.'));
        if r['sheets']:sub('Fichas individuais');txt(f"{len(r['sheets'])} fichas com perfil e coordenadas foram geradas como PNG separados; consulte os arquivos pelo ID. Não equivalem a moldes 1:1.")
        def footer(c,doc):
            c.setStrokeColor(green);c.line(44,38,A4[0]-44,38);c.setFont('Helvetica',8);c.setFillColor(mut);c.drawString(44,25,f"Ateliê & STEAM | {r['project_id']} R{r['revision']:03d} | Preliminar");c.drawRightString(A4[0]-44,25,str(doc.page))
        SimpleDocTemplate(str(d/'manual-construtivo.pdf'),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=42,bottomMargin=52,title='Manual construtivo').build(story,onFirstPage=footer,onLaterPages=footer)
        (d/'manual.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
        dest.mkdir()
        try:
            for f in d.iterdir():os.replace(f,dest/f.name)
        except Exception:shutil.rmtree(dest);raise
    return dict(directory=str(dest),files=sorted(x.name for x in dest.iterdir()),**r)
