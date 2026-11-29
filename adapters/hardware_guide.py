"""Illustrated nominal hardware guide. Original vector diagrams, not manufacturing approval."""
from pathlib import Path
from html import escape
from reportlab.graphics.shapes import Drawing,Rect,Line,String,Circle,Polygon
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.pagesizes import A4
from hardware import _model
from connections import fingerprint
import tempfile,os,shutil

WOOD=colors.HexColor('#E4C8A0');STEEL=colors.HexColor('#557A83');EDGE=colors.HexColor('#786449');INK=colors.HexColor('#244C43');BORE=colors.HexColor('#F7F6F1');GREEN=colors.HexColor('#79A18D')
def diagram(r):
    d=Drawing(485,214)
    def rect(x,y,w,h,c,stroke=EDGE):d.add(Rect(x,y,w,h,fillColor=c,strokeColor=stroke,strokeWidth=.8))
    def line(x,y,X,Y,c=INK,w=.8):d.add(Line(x,y,X,Y,strokeColor=c,strokeWidth=w))
    def lab(x,y,s,sz=10):d.add(String(x,y,s,fontName='Helvetica',fontSize=sz,fillColor=INK))
    def dim(x,X,y,s):
        line(x,y,X,y);line(x,y-4,x,y+4);line(X,y-4,X,y+4);lab((x+X)/2-13,y-14,s,9)
    A,B=r['parts'];typ=r['type']
    if typ=='screw':
        f=r['first_depth'];b=r['length']-f;scale=min(210/(f+b+r['tip_reserve']+r['head_height']),7);x=48;seam=x+f*scale;end=seam+b*scale;R=end+r['tip_reserve']*scale;yc=116
        rect(x,64,seam-x,98,WOOD);rect(seam,64,R-seam,98,WOOD)
        rect(x,yc-r['clearance_diameter']*scale/2,seam-x,r['clearance_diameter']*scale,BORE)
        rect(seam,yc-r['pilot_diameter']*scale/2,end-seam,r['pilot_diameter']*scale,BORE)
        rect(x,yc-r['shaft_diameter']*scale/2,end-x,r['shaft_diameter']*scale,STEEL,STEEL)
        rect(x-r['head_height']*scale,yc-r['head_diameter']*scale/2,r['head_height']*scale,r['head_diameter']*scale,STEEL,STEEL)
        lab(x+3,174,A);lab(seam+3,174,B);dim(x,seam,52,f'{f:g} mm');dim(seam,end,52,f'{b:g} mm')
        line((x+seam)/2,yc+12,300,190);lab(306,187,f'Passante Ø {r["clearance_diameter"]:g}')
        line((seam+end)/2,yc-8,300,103);lab(306,100,f'Pré-furo Ø {r["pilot_diameter"]:g}')
        lab(306,79,'Cabeça externa; sem escarear.');lab(306,64,'Rosca e ponta simplificadas.')
    elif typ=='dowel':
        ea,eb=r['embed_a'],r['embed_b'];e,res=r['extra_depth'],r['tip_reserve'];scale=min(230/(ea+eb+2*(e+res)),9);x=30;seam=x+(ea+e+res)*scale;R=seam+(eb+e+res)*scale;yc=116;rad=r['bore_diameter']*scale/2
        rect(x,64,seam-x,98,WOOD);rect(seam,64,R-seam,98,WOOD)
        rect(seam-(ea+e)*scale,yc-rad,(ea+eb+2*e)*scale,2*rad,BORE);rect(seam-ea*scale,yc-r['diameter']*scale/2,(ea+eb)*scale,r['diameter']*scale,GREEN)
        lab(x+3,174,A);lab(seam+3,174,B);dim(seam-(ea+e)*scale,seam,52,f'{ea+e:g} mm');dim(seam,seam+(eb+e)*scale,52,f'{eb+e:g} mm')
        line(seam,yc+rad,300,184);lab(306,181,f'Cavilha Ø {r["diameter"]:g}')
        lab(306,163,f'Furos Ø {r["bore_diameter"]:g}');lab(306,145,'Dois furos cegos coaxiais.');lab(306,127,'Gabarito e batente de broca.')
    else:
        s=min(150/max(r['leg_u'],r['leg_v']),6);x,y=65,57;lu=r['leg_u']*s;lv=r['leg_v']*s;t=r['thickness']*s
        rect(x-18,y-18,lu+42,18,WOOD);rect(x-18,y,18,lv+16,WOOD)
        d.add(Polygon([x,y,x+lu,y,x+lu,y+t,x+t,y+t,x+t,y+lv,x,y+lv],fillColor=STEEL,strokeColor=INK));lab(x+10,y-32,A);lab(x-28,y+lv+18,B);line(x+t,y+lv*.75,290,182);lab(296,179,'Cantoneira interna em L');lab(296,161,f'Abas {r["leg_u"]:g} × {r["leg_v"]:g} mm');lab(296,143,f'Espessura {r["thickness"]:g} mm');lab(296,125,'Furos e fixadores não modelados.');lab(296,107,'Conferir catálogo e acesso.')
    lab(20,8,'Corte didático local; sem escala de impressão. Não representa tolerâncias ou resistência.',9)
    return d

def export_hardware_guide(model_result,root):
    source=model_result['source_project'];p,bom,_=_model(source,source['revision'],model_result['hardware'])
    if p!=model_result['project'] or fingerprint(p)!=model_result['project_sha256'] or fingerprint(source)!=model_result['source_sha256'] or bom!=model_result['purchased_bom']:raise ValueError('modelo divergente')
    root=Path(root);root.mkdir(parents=True,exist_ok=True);dest=root/f"{p['project_id']}-R{p['revision']:03d}-guia-ferragens"
    if dest.exists():raise FileExistsError('guia já exportado')
    styles=getSampleStyleSheet();styles['Heading1'].textColor=INK;styles['Heading2'].textColor=INK;styles.add(ParagraphStyle(name='Small',parent=styles['BodyText'],fontSize=9,leading=12))
    def P(s,sty='BodyText'):return Paragraph(escape(str(s)),styles[sty])
    methods={'screw':['Prenda e alinhe as peças a seco. Marque o eixo de fixação e confira a espessura medida.','Faça o furo de passagem e o pré-furo na peça receptora com brocas adequadas ao fixador real. Use batente; não atravesse a peça receptora.','Instale o parafuso com torque moderado. Confira cabeça, pontas, rachaduras e folgas. Não use como brinquedo antes da inspeção.'],'dowel':['Marque o mesmo eixo nas duas faces; use um gabarito de transferência e prenda as peças.','Faça os dois furos cegos com limitador de profundidade; teste diâmetro, alinhamento e ajuste em retalho.','Monte a seco antes de colar. Use adesivo conforme fabricante, mantenha as peças prensadas até cura.'],'bracket':['Posicione a cantoneira no canto e confira contato das abas e acesso às ferramentas.','Escolha ferragem real com furação e parafusos compatíveis. Marque conforme o fabricante.','Não perfure ou fixe a partir deste envelope: faltam dados de catálogo e dimensões dos parafusos.']}
    story=[P('Guia de ferragens | estudo geométrico','Title'),P(f"{p['project_id']} · R{p['revision']:03d} · {len(bom)} ferragem(ns) · preliminar"),Spacer(1,10),P('As dimensões são exemplos explícitos para verificar o modelo. Não constituem recomendação de compra nem de resistência. A furadeira, a parafusadeira e os grampos devem estar disponíveis; confirme brocas e limitadores de profundidade.'),Spacer(1,10)]
    for idx,(r,b) in enumerate(zip(model_result['hardware'],bom)):
        if idx:story.append(PageBreak())
        story += [P(f"{r['id']} — { {'screw':'Parafuso','dowel':'Cavilha','bracket':'Cantoneira'}[r['type']]}",'Heading1'),P(b['description']),Spacer(1,5),diagram(r),P('Como executar a técnica','Heading2')]
        story += [P(f'{i+1}. {x}') for i,x in enumerate(methods[r['type']])]
        story += [P('Ferramentas e segurança','Heading2'),P('Adulto: cortar, prender, furar e fixar. Criança: identificar peças, observar e decorar após cura e inspeção. Proteger olhos, manter cabelo e mãos afastados e não segurar a peça à mão durante a furação.'),P('Inspeção: estabilidade, ausência de pontas, cabeça saliente perigosa, farpas e peças pequenas soltas. Ensaiar em retalho antes do projeto.' ,'Small')]
    def foot(c,doc):c.setFont('Helvetica',8);c.setFillColor(INK);c.drawString(42,25,'Ateliê & STEAM | 0.8.2b | Não liberado para fabricação');c.drawRightString(A4[0]-42,25,str(doc.page))
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        path=Path(tmp)/'guia-ferragens.pdf';SimpleDocTemplate(str(path),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=34,bottomMargin=42).build(story,onFirstPage=foot,onLaterPages=foot);dest.mkdir();os.replace(path,dest/path.name)
    return dict(directory=str(dest),files=['guia-ferragens.pdf'],project_sha256=fingerprint(p),status='preliminar')
