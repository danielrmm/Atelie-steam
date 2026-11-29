"""Guia didático vetorial original; não usa imagens de terceiros nem simula dimensionamento."""
import json, tempfile, os, shutil
from pathlib import Path
from html import escape
from connections import review_connections, METHODS

def diagram(method):
    from reportlab.graphics.shapes import Drawing, Rect, Line, String, Polygon
    from reportlab.lib.colors import HexColor
    d=Drawing(465,155);wood=HexColor('#E3C8A2');edge=HexColor('#786144');green=HexColor('#43866E');ink=HexColor('#233B36');steel=HexColor('#536B77')
    def rect(x,y,w,h,c):d.add(Rect(x,y,w,h,fillColor=c,strokeColor=edge,strokeWidth=1))
    def line(x,y,X,Y,c=ink,w=1):d.add(Line(x,y,X,Y,strokeColor=c,strokeWidth=w))
    def label(x,y,s):d.add(String(x,y,s,fontName='Helvetica',fontSize=10,fillColor=ink))
    if method=='angled':
        d.add(Polygon([34,45,142,112,150,98,42,31],fillColor=wood,strokeColor=edge))
        d.add(Polygon([142,112,252,52,244,38,150,98],fillColor=wood,strokeColor=edge))
        line(142,112,150,98,green,3);line(149,105,294,118);label(298,115,'Encontro a detalhar')
        label(28,12,'Corte esquemático; ângulo depende das peças.')
    else:
        rect(34,30,230,18,wood);rect(34,48,18,85,wood);label(76,115,'Parede');label(185,15,'Base')
        if method in ('glue','cleat'):line(35,48,51,48,green,3)
        if method=='cleat':
            rect(52,48,30,30,HexColor('#B8D3C4'));line(53,49,53,77,green,3);line(53,49,81,49,green,3);line(67,67,148,96);label(152,93,'Sarrafo interno');label(152,79,'Cola nas duas faces')
        elif method=='screw':
            line(43,32,43,80,steel,3);line(35,32,51,32,steel,2);line(43,69,150,92);label(154,89,'Parafuso: exemplo de direção');label(154,75,'Pré-furo e comprimento a definir')
        elif method=='glue':line(43,48,142,93);label(146,90,'Cola na borda da peça')
        else:line(43,48,142,93);label(146,90,'Contato, sem fixação')
    return d

def export_connection_guide(project,root,records=None,available_tools=None):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    report=review_connections(project,records,available_tools);root=Path(root);root.mkdir(parents=True,exist_ok=True)
    dest=root/f"{project['project_id']}-R{project['revision']:03d}-conexoes"
    if dest.exists():raise FileExistsError('guia já exportado; use outro diretório')
    styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='Small',parent=styles['BodyText'],fontSize=9,leading=12,spaceAfter=3));styles['Title'].textColor=colors.HexColor('#244C43');styles['Heading2'].textColor=colors.HexColor('#244C43')
    def P(s,style='BodyText'):return Paragraph(escape(str(s)),styles[style])
    story=[P('Guia de conexões','Title'),P(f"{report['project_id']} | R{report['revision']:03d} | Estudo preliminar"),Spacer(1,10),P(f"{report['contact_count']} pares em contato planar; {report['reviewed_count']} com proposta; {report['unreviewed_count']} sem decisão. As áreas são de contato nominal, não resistência."),Spacer(1,10)]
    data=[[P(x,'Small') for x in ['Peças','Área (mm²)','Solução candidata','Pendência']]]
    for r in report['contacts']:
        pending=('; '.join(r['missing_tools']) if r['missing_tools'] else '—')
        if r.get('method')=='cleat':
            pending=(('Sarrafos: '+', '.join(r['reinforcements'])+'; ') if r.get('reinforcements') else 'Sarrafo não modelado; ')+pending
        if r.get('method')=='angled':pending='Detalhar ângulo/reforço; '+pending
        if not r.get('method'):pending='Decidir a ligação'
        data.append([P(' / '.join(r['parts']),'Small'),P(f"{r['area_mm2']:.1f}",'Small'),P(METHODS[r['method']]['title'] if r['method'] else 'Sem decisão','Small'),P(pending,'Small')])
    t=Table(data,colWidths=[78,68,150,191],repeatRows=1);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#D9E6E0')),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F3F6F4')]),('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#758E83'))]));story.append(t)
    for method in METHODS:
        rs=[r for r in report['contacts'] if r['method']==method]
        if not rs:continue
        s=METHODS[method];story += [PageBreak(),P(s['title'],'Heading1'),P('Ilustração didática genérica (não é desenho cotado da união).','Small'),diagram(method),P('Como executar','Heading2')]
        for i,step in enumerate(s['steps'],1):story.append(P(f'{i}. {step}'))
        story += [P('Materiais e ferramentas','Heading2'),P('Materiais: '+(', '.join(s['materials']) or 'nenhum nesta interface')),P('Ferramentas: '+(', '.join(s['tools']) or 'nenhuma nesta interface')),P('Pendentes de confirmação: '+(', '.join(sorted(set(x for r in rs for x in r['missing_tools']))) or 'nenhuma declarada')) ,P('Aplicação no projeto','Heading2')]
        for r in rs:story.append(P(' / '.join(r['parts'])+': '+r['rationale']+(' | Reforços: '+', '.join(r['reinforcements']) if r.get('reinforcements') else ''),'Small'))
        story += [P('Limites e segurança','Heading2'),P(s['limits']),P('Adulto executa cortes, furos e colagem; criança participa da marcação e decoração sem acesso às ferramentas perigosas. Não usar antes de verificar estabilidade e ausência de pontas/farpas.')]
    story += [Spacer(1,8),P('Status: preliminar. Nenhuma validação estrutural ou física foi realizada.','Small')]
    def footer(c,doc):
        c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#536B61'));c.drawString(42,24,'Ateliê & STEAM | Conexões 0.8.1 | Não liberado para fabricação');c.drawRightString(A4[0]-42,24,str(doc.page))
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage=Path(tmp);(stage/'conexoes.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        SimpleDocTemplate(str(stage/'guia-conexoes.pdf'),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=36,bottomMargin=40,title='Guia de conexões').build(story,onFirstPage=footer,onLaterPages=footer)
        dest.mkdir()
        try:
            for f in stage.iterdir():os.replace(f,dest/f.name)
        except Exception:shutil.rmtree(dest);raise
    return {'directory':str(dest),'report':report,'files':sorted(x.name for x in dest.iterdir())}
