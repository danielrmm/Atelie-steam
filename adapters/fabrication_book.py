"""Single-revision fabrication bundle. Recomputes existing modules; no release to manufacture."""
from pathlib import Path
from io import BytesIO
from collections import Counter
import copy, hashlib, json, math, os, tempfile, shutil, csv
from connections import fingerprint


def _require(ok, msg):
    if not ok: raise ValueError(msg)

def _write(path, data):
    Path(path).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')

def plan_materials(project, inventory, assignments, stock_basis, linear=None, cut_settings=None):
    from project_cli import check
    from fabrication import plan_cut, requirements, validate_inventory
    from physical_connections import plan_cleat_stock
    shapes=check(project);validate_inventory(inventory);settings=cut_settings or {}
    _require(stock_basis in ('hypothetical','measured','purchase_quote'),'declarar origem do estoque')
    requirements(project,assignments,settings.get('allowance',0))
    ids={p['id'] for p in project['parts']}; linear_ids=set(); lp=None
    if linear is not None:
        _require(set(linear)=={'ids','material','stock','settings'},'contrato de sarrafos inválido')
        li=linear['ids'];_require(isinstance(li,list) and bool(li) and len(li)==len(set(li)) and set(li)<=ids,'IDs lineares inválidos')
        linear_ids=set(li);records=[]
        for p,(solid,_) in zip(project['parts'],shapes):
            if p['id'] not in linear_ids:continue
            L,a,b=p['blank'];bb=solid.BoundingBox()
            _require(a==b and L>=a and assignments[p['id']]['material']==linear['material'] and assignments[p['id']]['grain'] in ('none','a'),'sarrafo deve ter seção quadrada, material e veio compatíveis')
            _require(all(math.isclose(x,y,abs_tol=1e-5) for x,y in zip(sorted([L,a,b]),sorted([bb.xlen,bb.ylen,bb.zlen]))) and math.isclose(solid.Volume(),L*a*b,abs_tol=1e-5),'sarrafo não é prisma retangular maciço alinhado')
            records.append(dict(id=p['id'],length_mm=L,section_mm=[a,b]))
        lp=plan_cleat_stock(dict(project=project,project_sha256=fingerprint(project),reinforcements=records),linear['stock'],**linear['settings'])
        lp['material']=linear['material']
    sheet_ids=ids-linear_ids;sp=None
    if sheet_ids:
        subset=copy.deepcopy(project)
        if linear_ids:subset.update(kind='freeform',parameters=None,parts=[p for p in subset['parts'] if p['id'] in sheet_ids])
        sp=plan_cut(subset,inventory,{k:v for k,v in assignments.items() if k in sheet_ids},**settings)
    allocated=[p['id'] for b in (sp or {}).get('boards',[]) for p in b['placements']]+[p['id'] for s in (lp or {}).get('stock',[]) for p in s['cuts']]
    missing=[p['id'] for p in (sp or {}).get('unplaced',[])]+(lp or {}).get('unplaced',[])
    _require(len(allocated+missing)==len(ids) and set(allocated+missing)==ids,'cobertura de materiais divergente')
    return dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),stock_basis=stock_basis,inventory_revision=inventory['revision'],inventory_sha256=fingerprint(inventory),sheet_scope=sorted(sheet_ids),linear_scope=sorted(linear_ids),sheet_plan=sp,linear_plan=lp,allocated=sorted(allocated),unplaced=sorted(missing),complete=not missing,limitations=['estoque não debitado','alocação heurística dos brutos; não é sequência operacional','plano de chapas de subconjunto tem hash próprio; vínculo com revisão integral neste registro','não valida resistência ou fabricação'])


def _sidecars(project, references, concept):
    from reference_library import link_reference_decisions
    from concept_design import link_concept
    if references is not None:
        _require(link_reference_decisions(project,references['references'],references['decisions'])==references,'referências divergentes ou desatualizadas')
    if concept is not None:
        _require(link_concept(project,concept['concept'],concept['features'])==concept,'conceito divergente ou desatualizado')


def _sha(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def audit_fabrication_book(project, directory):
    from project_cli import check
    check(project);root=Path(directory);m=json.loads((root/'manifesto.json').read_text(encoding='utf8'));ids={p['id'] for p in project['parts']}
    identity=all(m.get(k)==v for k,v in dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project)).items())
    files=m.get('files',{});bad=[]
    for rel,digest in files.items():
        p=root/rel
        if not p.resolve().is_relative_to(root.resolve()) or p.is_symlink() or not p.is_file() or _sha(p)!=digest:bad.append(rel)
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p!=root/'manifesto.json'}
    missing_roles=[x for x in ('caderno.pdf','materiais.csv','99-dados/projeto.json','99-dados/materiais.json','99-dados/manual.json','99-dados/entrada.json','99-dados/visual.json','99-dados/CAD/revision.json','manual-construtivo.pdf','fichas-individuais.pdf','ferragens.csv','vistas/principal.png','vistas/posterior.png','vistas/cad-prancha.png') if x not in files]
    try:
        mat=json.loads((root/'99-dados/materiais.json').read_text());man=json.loads((root/'99-dados/manual.json').read_text());inp=json.loads((root/'99-dados/entrada.json').read_text())
        same=mat==plan_materials(project,**inp['materials'])
        coverage=set(mat['allocated']+mat['unplaced'])==ids and len(mat['allocated']+mat['unplaced'])==len(ids)
        stages=[k for s in man['stages'] for k in s['add']];sheets=[s['id'] for s in man['sheets']]
        man_ok=man['project_sha256']==fingerprint(project) and set(stages)==ids and len(stages)==len(ids) and set(sheets)==ids and len(sheets)==len(ids)
        for s in man['sheets']:
            man_ok=man_ok and all('fichas/'+f in files for f in s['files'])
        for s in man['stages']:man_ok=man_ok and 'montagem/'+s['image'] in files
        from assembly_manual import review_assembly
        expected=review_assembly(project,inp['stages'],records=inp['records'],available_tools=inp['available_tools'],hardware_result=inp['hardware_result'],family=inp['family'])
        # Export adds images and hidden IDs per step; compare the underlying plan.
        actual_manual={k:man[k] for k in expected}
        actual_manual['stages']=[{k:r[k] for k in e} for r,e in zip(man['stages'],expected['stages'])]
        man_ok=man_ok and actual_manual==expected and json.loads((root/'99-dados/CAD/revision.json').read_text())==project
        vis=json.loads((root/'99-dados/visual.json').read_text());man_ok=man_ok and vis['project_sha256']==fingerprint(project)
        if mat['sheet_plan']:man_ok=man_ok and all(f'cortes/plano-chapa-{i:02d}.png' in files for i in range(1,len(mat['sheet_plan']['boards'])+1))
        if mat['linear_plan']:man_ok=man_ok and 'cortes/plano-linear.png' in files
        _sidecars(project,inp.get('references'),inp.get('concept'))
    except (KeyError,ValueError,TypeError,OSError):same=coverage=man_ok=False
    checks=dict(identity=identity,hashes=not bad,inventory_of_files=actual==set(files),required_files=not missing_roles,materials_recomputed=same,materials_coverage=coverage,manual_coverage=man_ok)
    return dict(checks=checks,invalid_files=bad,missing_roles=missing_roles,document_integrity=all(checks.values()),fabrication_released=False,limitations=['integridade local, não assinatura digital','não comprova veracidade das premissas nem resistência'])


def export_fabrication_book(project, stages, inventory, assignments, stock_basis, root, records=None, available_tools=None, hardware_result=None, family=False, details=None, materials=None, explosion=None, linear=None, cut_settings=None, references=None, concept=None, title=None):
    from project_cli import check, export_project
    from assembly_manual import export_assembly_manual
    from visual_guide import export_visual_guide
    from render_project import render_model
    from PIL import Image
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as PDFImage, PageBreak, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.colors import HexColor, white
    from reportlab.lib.pagesizes import A4
    from pypdf import PdfReader, PdfWriter
    from html import escape
    check(project);_sidecars(project,references,concept)
    material_input=dict(inventory=inventory,assignments=assignments,stock_basis=stock_basis,linear=linear,cut_settings=cut_settings)
    mat=plan_materials(project,**material_input)
    title=title or project['project_id'];_require(isinstance(title,str) and 0<len(title)<=120,'título inválido')
    root=Path(root);root.mkdir(parents=True,exist_ok=True);dest=root/f"{project['project_id']}-R{project['revision']:03d}-caderno"
    if dest.exists():raise FileExistsError('caderno já exportado; preserve revisão')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        tmp=Path(tmp);out=tmp/'entrega';out.mkdir();data=out/'99-dados';data.mkdir();fichas=out/'fichas';fichas.mkdir();mont=out/'montagem';mont.mkdir();vis=out/'vistas';vis.mkdir();cut=out/'cortes';cut.mkdir()
        cad=export_project(project,tmp);shutil.move(cad['directory'],str(data/'CAD'))
        v=export_visual_guide(project,tmp,materials=materials,explosion=explosion,part_ids=[]);vd=Path(v['directory'])
        ort=render_model(project,tmp);od=Path(ort['directory'])
        for p in vd.glob('*.png'):shutil.copy2(p,vis/p.name)
        for p in od.glob('*.png'):shutil.copy2(p,vis/('cad-'+p.name))
        shutil.copy2(vd/'guia-visual.json',data/'visual.json')
        manual=export_assembly_manual(project,stages,tmp,records=records,available_tools=available_tools,hardware_result=hardware_result,family=family,details=details,include_sheets=True);md=Path(manual['directory'])
        _require(manual['project_sha256']==fingerprint(project) and v['project_sha256']==fingerprint(project),'produto de revisão divergente')
        for s in manual['sheets']:
            for f in s['files']:shutil.copy2(md/f,fichas/f)
        for p in md.glob('*.png'):
            if p.name.startswith(('etapa-','detalhe-')):shutil.copy2(p,mont/p.name)
        shutil.copy2(md/'manual.json',data/'manual.json');shutil.copy2(md/'manual-construtivo.pdf',out/'manual-construtivo.pdf')
        _write(data/'projeto.json',project);_write(data/'materiais.json',mat);_write(data/'entrada.json',dict(materials=material_input,references=references,concept=concept,stages=stages,records=records,available_tools=available_tools,hardware_result=hardware_result,family=family,details=details,appearance=materials,explosion=explosion,title=title))
        if mat['sheet_plan']:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_agg import FigureCanvasAgg
            from matplotlib.patches import Rectangle
            for i,b in enumerate(mat['sheet_plan']['boards'],1):
                W,H=b['size_mm'];fig=Figure(figsize=(6,6.4),facecolor='white');FigureCanvasAgg(fig);ax=fig.add_axes([.09,.08,.85,.84]);ax.add_patch(Rectangle((0,0),W,H,facecolor='#deded8',edgecolor='#52665f'))
                for x,y,w,h in b['remainders_mm']:ax.add_patch(Rectangle((x,y),w,h,facecolor='#f3ecdb',edgecolor='#b8a78a',lw=.5))
                for q in b['placements']:
                    x,y,w,h=q['rect_mm'];ax.add_patch(Rectangle((x,y),w,h,facecolor='#b2cfc2',edgecolor='#315e50',lw=.8));ax.text(x+w/2,y+h/2,q['id'],ha='center',va='center',rotation=90 if h>2*w else 0,fontsize=max(4,min(10,250*min(w,h)/max(W,H))),color='#233e37',clip_on=True)
                for c in b['cuts']:
                    x,y,w,h=c['parent'];k=c['kerf_mm'];at=c['at'];a=(at,y,k,h) if c['axis']=='x' else (x,at,w,k);ax.add_patch(Rectangle(a[:2],*a[2:],facecolor='#7c6c56',lw=0))
                ax.set(xlim=(0,W),ylim=(H,0),aspect='equal',xlabel='mm',ylabel='mm',title=b['id']+' | '+f'{W:g} × {H:g} × {b["thickness_mm"]:g} mm');ax.tick_params(labelsize=8);fig.savefig(cut/f'plano-chapa-{i:02d}.png',dpi=170)
        if mat['linear_plan']:
            from matplotlib.figure import Figure
            from matplotlib.backends.backend_agg import FigureCanvasAgg
            from matplotlib.patches import Rectangle
            used=[b for b in mat['linear_plan']['stock'] if b['cuts']];n=max(1,len(used));fig=Figure(figsize=(10,1.4*n+1.1));FigureCanvasAgg(fig)
            for i,b in enumerate(used,1):
                ax=fig.add_subplot(n,1,i);L=b['length_mm'];ax.add_patch(Rectangle((0,0),L,1,facecolor='#e5d3b6',edgecolor='#7c6c56'))
                for q in b['cuts']:
                    x=q['start_mm'];w=q['blank_mm'];ax.add_patch(Rectangle((x,0),w,1,facecolor='#a3c9b8',edgecolor='#327a65'));ax.text(x+w/2,.5,q['id'],ha='center',va='center',fontsize=8,clip_on=True);ax.add_patch(Rectangle((x+w,0),q['kerf_mm'],1,facecolor='#7c6c56'))
                ax.set(xlim=(0,L),ylim=(-.1,1.15),yticks=[],title=b['id']+' | seção '+str(b['section_mm'])+' mm');ax.tick_params(axis='x',labelsize=8);ax.set_xlabel('mm',fontsize=8)
            if not used:fig.text(.5,.5,'Nenhum sarrafo alocado',ha='center')
            fig.tight_layout();fig.savefig(cut/'plano-linear.png',dpi=150,bbox_inches='tight')
        bom=[];by_id={k:b['id'] for b in (mat['sheet_plan'] or {}).get('boards',[]) for k in [p['id'] for p in b['placements']]};by_id.update({p['id']:s['id'] for s in (mat['linear_plan'] or {}).get('stock',[]) for p in s['cuts']})
        for p in project['parts']:bom.append([p['id'],p['name'],assignments[p['id']]['material'],' × '.join(f'{x:g}' for x in p['blank']),by_id.get(p['id'],'NÃO ALOCADO')])
        with (out/'materiais.csv').open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f,delimiter=';');w.writerow(['ID','Componente','Material proposto','Bruto nominal mm','Estoque']);w.writerows(bom)
        with (out/'ferragens.csv').open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f,delimiter=';');w.writerow(['ID','Tipo','Quantidade nominal','Descrição']);w.writerows([h['id'],h['type'],1,h['description']] for h in manual['hardware'])
        styles=getSampleStyleSheet();ink=HexColor('#263b37');green=HexColor('#327a65');mut=HexColor('#53665f')
        for n,size,lead,bold,color in [('BookH',23,27,True,ink),('BookSub',13,17,True,green),('BookT',10.5,14.5,False,ink),('BookS',9,12,False,mut)]:styles.add(ParagraphStyle(name=n,fontName='Helvetica-Bold' if bold else 'Helvetica',fontSize=size,leading=lead,textColor=color,spaceAfter=7,keepWithNext=n in ('BookH','BookSub')))
        def para(s,style='BookT'):return Paragraph(escape(str(s)),styles[style])
        def pic(p,maxh=430):
            with Image.open(p) as im:w,h=im.size
            k=min(505/w,maxh/h);return PDFImage(str(p),width=w*k,height=h*k)
        def table(rows,widths):
            t=Table([[para(x,'BookS') for x in r] for r in rows],colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#dcebe4')),('ROWBACKGROUNDS',(0,1),(-1,-1),[white,HexColor('#f3f5f1')]),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),5)]));return t
        def pdf(path,story,pagesize=A4):
            def footer(c,d):c.setFont('Helvetica',8);c.setFillColor(mut);c.drawString(44,24,f"Ateliê & STEAM | {project['project_id']} R{project['revision']:03d} | PRELIMINAR");c.drawRightString(pagesize[0]-44,24,str(d.page))
            SimpleDocTemplate(str(path),pagesize=pagesize,leftMargin=44,rightMargin=44,topMargin=40,bottomMargin=45).build(story,onFirstPage=footer,onLaterPages=footer)
        # Each section independently paginated; assemble with PDF bookmarks.
        sections=[]
        def section(name,story,pagesize=A4):
            path=tmp/f'chapter-{len(sections)}.pdf';pdf(path,story,pagesize);sections.append((name,path))
        s=[para('Concepção e vistas gerais','BookH'),para('Dimensões externas calculadas: '+' × '.join(f'{x:.1f}' for x in ort['bounds_mm'])+' mm (XYZ).'),pic(vis/'principal.png',350),para('Acabamento simulado; ferragens externas omitidas. Sem escala de impressão.','BookS')]
        if concept:
            c=concept['concept'];sel=next(x for x in c['concepts'] if x['id']==c['selected']);s += [para('Conceito selecionado: '+sel['name'],'BookSub'),para(sel['form']+' — '+sel['layout'])]+[para(f"{f['feature']}: {f['status']} — {f['reason']}") for f in concept['features']]
        else:s.append(para('Conceito: não vinculado nesta revisão; nenhuma imagem conceitual foi presumida.'))
        s += [PageBreak(),para('Vistas de acesso','BookH'),pic(vis/'posterior.png'),PageBreak(),para('Projeções CAD','BookH'),pic(vis/'cad-prancha.png',510)]
        if (vis/'explodido-identificado.png').exists():s += [PageBreak(),para('Componentes separados','BookH'),pic(vis/'explodido-identificado.png',540)]
        else:s.append(para('Explodido identificado não solicitado; consulte a prancha de separação ilustrativa e as etapas.','BookS'))
        section('Concepção e vistas',s)
        s=[para('Materiais e aproveitamento','BookH'),para({'hypothetical':'Estoque hipotético; não é cotação nem compra confirmada.','measured':'Estoque informado como medido; verificar condição.','purchase_quote':'Estoque informado a partir de cotação; conferir disponibilidade.'}[stock_basis]),para(f"{len(mat['allocated'])}/{len(project['parts'])} brutos alocados. Sem dupla contagem de chapas e sarrafos."),table([['ID','Peça','Material','Bruto (mm)','Estoque']]+bom,[44,132,110,126,95])]
        if mat['unplaced']:s.append(para('Não alocados: '+', '.join(mat['unplaced']),'BookSub'))
        if mat['sheet_plan']:
            sp=mat['sheet_plan'];s += [PageBreak(),para('Plano de corte de chapas','BookH'),para(f"{sp['placed']}/{sp['required']} brutos; rendimento {sp['utilization_percent']}%. Margem {sp['settings']['margin_mm']} mm, kerf {sp['settings']['kerf_mm']} mm, reserva por borda {sp['settings']['allowance_per_edge_mm']} mm."),para('Verde: bruto; bege: sobra candidata; cinza: margem; marrom: largura do corte. Contornos finais, chanfros e furos nas fichas.','BookS')]
            for i,b in enumerate(sp['boards'],1):
                if i>1:s.append(PageBreak())
                s += [pic(cut/f'plano-chapa-{i:02d}.png',400),para(b['id']+' | '+' × '.join(map(str,b['size_mm']))+' mm · '+b['material'],'BookSub'),table([['Peça','X','Y','A em X','B em Y','Rotação']]+[[p['id'],*map(str,p['rect_mm']),('Sim' if p['rotated'] else 'Não')] for p in b['placements']],[100,80,80,80,80,87])]
        if mat['linear_plan']:
            lp=mat['linear_plan'];s += [PageBreak(),para('Plano linear de sarrafos','BookH'),para(f"{lp['placed']}/{lp['required']} alocados em seção pronta. Material: {lp['material']}. Margem por ponta {lp['settings']['end_margin_mm']} mm; kerf {lp['settings']['kerf_mm']} mm.")]
            s.append(pic(cut/'plano-linear.png',300))
            for stock in lp['stock']:
                if not stock['cuts']:continue
                s += [para(f"{stock['id']} | {stock['length_mm']} mm · seção {stock['section_mm']} mm · sobra candidata {stock['remaining_mm']} mm",'BookSub'),table([['Peça','Nominal','Bruto','Início','Kerf']]+[[p['id'],p['nominal_mm'],p['blank_mm'],p['start_mm'],p['kerf_mm']] for p in stock['cuts']],[100,100,100,100,107])]
        s += [para('Ferragens e consumíveis','BookSub')]
        if manual['hardware']:s += [para(h['id']+' · 1 unidade nominal · '+h['description']) for h in manual['hardware']]
        else:s.append(para('Nenhuma ferragem modelada; isso não significa que não sejam necessárias.'))
        s.append(para('Adesivo, lixas e demais consumíveis: confirmar tipo e quantidade após resolver conexões. Não comprar somente com base neste estudo.'))
        section('Materiais e planos de corte',s)
        sections.append(('Manual construtivo',out/'manual-construtivo.pdf'))
        s=[para('Referências e decisões','BookH')]
        if references:
            for r in references['references']:s += [para(r['title'],'BookSub'),para(r['url']),para('Acesso: '+r['access']+' | licença: '+r['license'],'BookS')]
            for d in references['decisions']:s += [para(d['decision'],'BookSub'),para(d['rationale']),para('Fontes: '+', '.join(d['references'])+' | peças: '+', '.join(d['parts'])),para('Pendente: '+d['pending'])]
        else:s.append(para('Nenhuma referência externa vinculada a esta revisão. Não foram atribuídas fontes retroativamente.'))
        s += [para('Conferência e pendências','BookH'),para(f"{manual['reviewed_count']}/{manual['contact_count']} contatos com proposta; {manual['unreviewed_count']} sem decisão. Documentação não equivale a aprovação de fabricação.")]+[para(b,'BookS') for b in manual['blockers']]
        section('Referências e verificações',s)
        # Landscape sheets preserve more of the original diagram size.
        from reportlab.lib.pagesizes import landscape
        for sheet in manual['sheets']:
            story=[]
            for i,f in enumerate(sheet['files']):
                if i:story.append(PageBreak())
                with Image.open(fichas/f) as im:w,h=im.size
                scale=min(740/w,495/h);story.append(PDFImage(str(fichas/f),width=w*scale,height=h*scale))
            section('Ficha '+sheet['id'],story,landscape(A4))
        # Cover + concise index. PDF outlines are linked; chapter page numbers calculated after cover.
        cover=tmp/'cover.pdf';prefix=[para(title,'BookH'),para(f"Caderno de fabricação | {project['project_id']} · R{project['revision']:03d}",'BookSub'),para('ESTUDO PRELIMINAR — NÃO LIBERADO PARA FABRICAÇÃO','BookSub'),pic(vis/'principal.png',315),para(f"{len(project['parts'])} componentes · {len(stages)} etapas · {len(mat['allocated'])}/{len(project['parts'])} brutos alocados"),para('Use os marcadores do PDF para navegar. Consulte os planos e fichas antes de decidir a fabricação. Medidas em milímetros.'),para('Índice de capítulos','BookSub')]
        cover_story=prefix+[para(n,'BookS') for n,_ in sections[:4]]+[para('Anexo: fichas individuais por ID.','BookS')];pdf(cover,cover_story)
        ncover=len(PdfReader(cover).pages);starts=[];pos=ncover
        for n,p in sections:starts.append((n,pos+1));pos+=len(PdfReader(p).pages)
        pdf(cover,prefix+[para(f'{n} — p. {pg}','BookS') for n,pg in starts[:4]]+[para(f'Anexo: fichas individuais — p. {starts[4][1]}','BookS')]);_require(len(PdfReader(cover).pages)==ncover,'índice mudou paginação')
        writer=PdfWriter();writer.append(str(cover),outline_item='Capa e índice',import_outline=False)
        for n,p in sections:writer.append(str(p),outline_item=n,import_outline=False)
        # Replace local chapter page numbers with absolute PDF pagination.
        from reportlab.pdfgen import canvas
        for i,pg in enumerate(writer.pages,1):
            mem=BytesIO();w,h=float(pg.mediabox.width),float(pg.mediabox.height);c=canvas.Canvas(mem,pagesize=(w,h));c.setFillColor(white);c.rect(w-90,17,60,17,stroke=0,fill=1);c.setFillColor(mut);c.setFont('Helvetica',8);c.drawRightString(w-44,24,str(i));c.save();mem.seek(0);pg.merge_page(PdfReader(mem).pages[0])
        writer.add_metadata({'/Title':title+' | Caderno de fabricação','/Subject':'Estudo preliminar — não liberado'})
        writer.write(str(out/'caderno.pdf'));writer.close()
        _require(len(PdfReader(out/'caderno.pdf').pages)==pos,'paginação divergente')
        # Separate sheets PDF for workshop consultation.
        w=PdfWriter()
        for n,p in sections[4:]:w.append(str(p),outline_item=n,import_outline=False)
        w.write(str(out/'fichas-individuais.pdf'));w.close()
        report=dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),pages=pos,chapters=starts,parts=len(project['parts']),stages=len(stages),allocated=len(mat['allocated']),unplaced=mat['unplaced'],pending=manual['blockers'],fabrication_released=False,stock_basis=stock_basis,files={p.relative_to(out).as_posix():_sha(p) for p in out.rglob('*') if p.is_file()})
        _write(out/'manifesto.json',report);audit=audit_fabrication_book(project,out);_require(audit['document_integrity'],'auditoria de exportação falhou')
        dest.mkdir()
        try:
            for f in out.iterdir():os.replace(f,dest/f.name)
        except Exception:shutil.rmtree(dest);raise
    return dict(directory=str(dest),**report,audit=audit)
