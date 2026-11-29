#!/usr/bin/env python3
"""Panel box: reuse v0.1 geometry; export BREP assembly, true DXF dimensions, A3 sheets. Requires cadquery, reportlab, ezdxf. Nominal only."""
import sys, json, math, csv, itertools
from pathlib import Path
from painel_box import generate
import cadquery as cq
import ezdxf
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color, white
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader

def main(p,out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 items,placed,missing=generate(p);W,D,H,t,RW,RD,A,B=[p[k] for k in ('width','depth','height','thickness','roof_width','roof_depth','door_width','door_height')]
 # Fixed A3 demo template: guard against overflow; larger projects need adaptive layout.
 if not (W<=470 and D<=410 and H<=390 and RW<=500 and RD<=440 and all(max(a[4])<=550 for a in items)): raise ValueError('Geometria fora do limite gráfico deste modelo A3; use modelo de prancha adaptado.')
 solids=[];assy=cq.Assembly(name='Casinha');palette=['#D9C5A5','#E9DCC4','#CEB58E','#CDB48C','#CDB48C','#E0C9A4','#E0C9A4','#D8BE97']
 for a,col in zip(items,palette):
  shape=cq.Solid.makeBox(*a[3],cq.Vector(*a[2]));assert shape.isValid();solids.append(shape);h=HexColor(col);assy.add(shape,name=a[0],color=cq.Color(h.red,h.green,h.blue))
 assy.export(str(out/'montagem.step')); comp=cq.Compound.makeCompound(solids); cq.exporters.export(comp,str(out/'montagem.stl'))
 bb=comp.BoundingBox();expected=sum(math.prod(a[3]) for a in items);assert abs(comp.Volume()-expected)<.01
 imported=cq.importers.importStep(str(out/'montagem.step')).val(); assert abs(imported.Volume()-expected)<.1;assert len(imported.Solids())==len(items)
 for i,j in itertools.combinations(range(len(solids)),2): assert solids[i].intersect(solids[j]).Volume()<1e-5
 for label,d in [('isometrica',(1,-1,1)),('frente',(0,-1,0)),('lateral',(1,0,0)),('superior',(0,0,1))]:
  cq.exporters.export(comp,str(out/(label+'.svg')),opt={'projectionDir':d,'showAxes':False,'showHidden':False,'width':700,'height':500,'marginLeft':35,'marginTop':35})
 # individual flat panel blanks in 1:1 mm, dimension entities not line imitations
 doc=ezdxf.new('R2013');doc.units=4;msp=doc.modelspace();doc.layers.new('CONTORNOS',dxfattribs={'color':7});doc.layers.new('COTAS',dxfattribs={'color':4});doc.layers.new('IDENTIFICACAO',dxfattribs={'color':3})
 x=y=0
 for a in items:
  l,w=a[4];msp.add_lwpolyline([(x,y),(x+l,y),(x+l,y+w),(x,y+w)],close=True,dxfattribs={'layer':'CONTORNOS'});msp.add_text(a[0],height=16,dxfattribs={'insert':(x+10,y+10),'layer':'IDENTIFICACAO'})
  for angle,base,p1,p2 in [(0,(x,y-28),(x,y),(x+l,y)),(90,(x+l+28,y),(x+l,y),(x+l,y+w))]:
   d=msp.add_linear_dim(base=base,p1=p1,p2=p2,angle=angle,dimstyle='Standard',override={'dimtxt':12,'dimasz':7,'dimgap':4,'dimexo':3,'dimexe':4,'dimdec':1,'dimzin':8},dxfattribs={'layer':'COTAS'});d.render()
  x+=l+110
 doc.saveas(out/'pecas-cotadas.dxf');rd=ezdxf.readfile(out/'pecas-cotadas.dxf');assert len(rd.modelspace().query('DIMENSION'))==2*len(items);assert not rd.audit().errors
 with (out/'pecas.csv').open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f);wr.writerow(['ID','Peça','Qtd','Comprimento mm','Largura mm','Espessura mm']);wr.writerows((a[0],a[1],1,*a[4],t) for a in items)
 # A3 vector pages, units in mm, true paper scale for orthographic and part views
 c=canvas.Canvas(str(out/'pranchas.pdf'),pagesize=landscape(A3));c.setTitle('Casinha de gato | Pranchas de estudo 0.2');ink=HexColor('#25343B');muted=HexColor('#567078');accent=HexColor('#146B70');paper=HexColor('#F4F7F6');wood=HexColor('#E6D3B2')
 def line(x,y,X,Y,co=ink,w=.25): c.setStrokeColor(co);c.setLineWidth(w*mm);c.line(x*mm,y*mm,X*mm,Y*mm)
 def rect(x,y,w,h,fill=None,stroke=ink,lw=.25):c.setStrokeColor(stroke);c.setLineWidth(lw*mm);c.setFillColor(fill or white);c.rect(x*mm,y*mm,w*mm,h*mm,stroke=1,fill=bool(fill))
 def text(x,y,s,size=10,co=ink,bold=False,align='left'):
  c.setFillColor(co);c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);getattr(c,{'left':'drawString','center':'drawCentredString','right':'drawRightString'}[align])(x*mm,y*mm,str(s))
 def header(n,title,sub):
  text(14,282,'ATELIÊ & STEAM  /  CADERNO DE PROJETO',10,accent,True);text(14,270,title,23,ink,True);text(14,262,sub,10,muted);line(14,257,406,257,accent,.5)
  line(14,19,406,19,accent,.4);text(14,12,'CASINHA DE GATO  •  ESTUDO NOMINAL  •  NÃO LIBERADO PARA CORTE',9,ink,True);text(406,12,f'REV 02   |   {n}/4   |   A3   |   mm',9,muted,True,'right')
 def panel(x,y,w,h,label):rect(x,y,w,h,None,HexColor('#D1DADB'),.18);text(x+5,y+h-9,label,11,accent,True)
 def dim(x1,y1,x2,y2,off,label):
  hor=abs(y2-y1)<1e-8; co=accent
  if hor:
   Y=y1+off
   for X,y in [(x1,y1),(x2,y2)]:line(X,y,X,Y+(2 if off>0 else -2),co,.18);line(X-1.2,Y-1.2,X+1.2,Y+1.2,co,.25)
   line(x1,Y,x2,Y,co,.18);text((x1+x2)/2,Y+1.7,label,10,co,True,'center')
  else:
   X=x1+off
   for x,Y in [(x1,y1),(x2,y2)]:line(x,Y,X+(2 if off>0 else -2),Y,co,.18);line(X-1.2,Y-1.2,X+1.2,Y+1.2,co,.25)
   line(X,y1,X,y2,co,.18);c.saveState();c.translate((X-1.7)*mm,(y1+y2)/2*mm);c.rotate(90);text(0,0,label,10,co,True,'center');c.restoreState()
 def fmt(v):return f'{v:g}'
 # orthographic visible-face projection with painting back to front, exact coordinates
 def ortho(x,y,scale,view):
  if view=='front': axes=(0,2); depth=1; front=-1
  elif view=='right': axes=(1,2);depth=0;front=1
  else: axes=(0,1);depth=2;front=1
  for a in sorted(items,key=lambda a:front*(a[2][depth]+a[3][depth]/2)):
   o,s=a[2],a[3];rect(x+o[axes[0]]*scale,y+o[axes[1]]*scale,s[axes[0]]*scale,s[axes[1]]*scale,HexColor('#B4A48B') if view=='front' and a[0]=='P03' else wood,ink,.25)
 def iso(x,y,scale,exploded=False):
  # orthographic axonometric faces of the exact panel solids, camera (1,-1,1)
  offsets=[(0,0,-155),(0,0,145),(0,130,0),(-135,0,0),(135,0,0),(-50,-140,0),(50,-140,0),(0,-140,65)] if exploded else [(0,0,0)]*8
  def proj(v): X,Y,Z=v;return (x+scale*(X+Y)*math.sqrt(.5),y+scale*(Z*math.sqrt(2/3)+(-X+Y)/math.sqrt(6)))
  faces=[]
  for a,col,off in zip(items,palette,offsets):
   o=[a[2][i]+off[i] for i in range(3)];s=a[3];base=HexColor(col)
   for axis,side,shade in [(0,1,.82),(1,0,.94),(2,1,1.06)]:
    other=[j for j in range(3) if j!=axis];vs=[]
    for u,v in [(0,0),(1,0),(1,1),(0,1)]:
     q=o.copy();q[axis]+=side*s[axis];q[other[0]]+=u*s[other[0]];q[other[1]]+=v*s[other[1]];vs.append(q)
    dep=sum(v[0]-v[1]+v[2] for v in vs)/4;faces.append((dep,vs,Color(*[min(1,z*shade) for z in (base.red,base.green,base.blue)])))
  for dep,vs,col in sorted(faces,key=lambda a:a[0]):
   ps=[proj(v) for v in vs];path=c.beginPath();path.moveTo(ps[0][0]*mm,ps[0][1]*mm)
   for X,Y in ps[1:]:path.lineTo(X*mm,Y*mm)
   path.close();c.setFillColor(col);c.setStrokeColor(ink);c.setLineWidth(.28*mm);c.drawPath(path,fill=1,stroke=1)
  if exploded:
   # IDs in isolated margin with leader from component centers, no claim of assembly order
   for a,off in zip(items,offsets):
    q=[a[2][i]+off[i]+a[3][i]/2 for i in range(3)];X,Y=proj(q);c.setFillColor(white);c.setStrokeColor(accent);c.circle(X*mm,Y*mm,3.8*mm,fill=1,stroke=1);text(X,Y-1,a[0],8,accent,True,'center')
 # 1 overview: assembled and exploded, generous whitespace
 header(1,'Conjunto e componentes','Geometria nominal • perspectivas axonométricas • representação sem escala de impressão')
 panel(14,32,172,213,'01   MODELO MONTADO');panel(192,32,214,213,'02   COMPONENTES SEPARADOS')
 iso(34,108,.22);iso(234,124,.19,True)
 text(22,52,f'Corpo: {W:g} × {D:g} × {H:g} mm',12,ink,True);text(22,44,f'Teto: {RW:g} × {RD:g}  |  entrada: {A:g} × {B:g} mm',10,muted)
 text(200,49,'P01–P08: identificação vinculada à lista de peças.',10,muted);text(200,41,'Fixações, ventilação e montagem final ainda não definidas.',10,muted);c.showPage()
 # 2 orthographic exact scale 1:5, roof overhang included
 header(2,'Vistas gerais cotadas','Escala 1:5 em papel A3 a 100% • cotas em mm • vistas independentes identificadas')
 s=.2;x=36;y=140;ortho(x,y,s,'front');text(x,y+H*s+15,'FRENTE',11,accent,True);dim(x,y,x+W*s,y,-9,fmt(W));dim(x+W*s,y,x+W*s,y+H*s,13,fmt(H));u=(W-A)/2;dim(x+u*s,y+t*s,x+(u+A)*s,y+t*s,8,fmt(A));dim(x+u*s,y+t*s,x+u*s,y+(t+B)*s,8,fmt(B))
 x2=174;ortho(x2,y,s,'right');text(x2,y+H*s+15,'LATERAL DIREITA',11,accent,True);dim(x2,y,x2+D*s,y,-9,fmt(D));dim(x2+D*s,y,x2+D*s,y+H*s,12,fmt(H))
 x3=36;y3=33;ortho(x3,y3,s,'top');text(x3,y3+D*s+10,'SUPERIOR (TETO)',11,accent,True);dim(x3+(W-RW)/2*s,y3+(D-RD)/2*s,x3+(W+RW)/2*s,y3+(D-RD)/2*s,-7,fmt(RW));dim(x3+(W+RW)/2*s,y3+(D-RD)/2*s,x3+(W+RW)/2*s,y3+(D+RD)/2*s,12,fmt(RD))
 panel(295,130,111,114,'DADOS DE PROJETO');
 for i,v in enumerate([f'Espessura nominal: {t:g} mm','Painéis planos; juntas de topo.','Abertura: fundo visível na frente.','Teto sobreposto ao corpo.','Sem definição de furos e fixações.','Estoque e madeira não medidos.','Sem validação de carga/ventilação.']):text(301,218-11*i,v,10,muted)
 panel(174,31,232,83,'LEITURA E ESCALA');text(181,85,'As cotas governam; não medir a tela.',12,ink,True);text(181,74,'Imprimir em tamanho real (100%), sem ajustar à página.',10,muted);line(182,48,202,48,ink,.5);line(182,46,182,50);line(202,46,202,50);text(207,46,'100 mm reais na escala 1:5',10,muted);c.showPage()
 # 3 blank dimensions, scale 1:10 compact grid
 header(3,'Detalhamento das peças','Escala 1:10 em papel A3 a 100% • dimensões acabadas • espessura nominal comum')
 for i,a in enumerate(items):
  col=i%4;row=i//4;xx=14+col*99;yy=145-row*105;l,w=a[4];panel(xx,yy,95,100,f'{a[0]}  {a[1]}');X=xx+14;Y=yy+21;k=.1;rect(X,Y,l*k,w*k,wood);dim(X,Y,X+l*k,Y,-7,fmt(l));dim(X+l*k,Y,X+l*k,Y+w*k,9,fmt(w));text(xx+5,yy+7,f'1 peça  |  {t:g} mm de espessura',9,muted)
 c.showPage()
 # 4 cut plan, 1:12.5 if possible, label and tabular details
 header(4,'Aproveitamento de chapa','Distribuição heurística • não é uma sequência de serra • estoque hipotético')
 SW,SH=p['stock_width'],p['stock_height'];k=min(163/SW,196/SH);X=24;Y=40;rect(X,Y,SW*k,SH*k,paper,ink,.3)
 for a in placed:
  xx=X+a['x']*k;yy=Y+(SH-a['y']-a['h'])*k;ww=a['w']*k;hh=a['h']*k;rect(xx,yy,ww,hh,wood,ink,.2);text(xx+ww/2,yy+hh/2-1,a['id'],8 if hh>4 else 6,ink,True,'center')
 dim(X,Y,X+SW*k,Y,-9,fmt(SW));dim(X+SW*k,Y,X+SW*k,Y+SH*k,10,fmt(SH));text(150,238,'LISTA DE CORTE',13,accent,True)
 headers=['ID','Peça','Comp.','Larg.','Qtd.'];positions=[151,171,278,320,363];rect(147,222,257,10,paper,paper)
 for X,h in zip(positions,headers):text(X,225,h,10,ink,True)
 for i,a in enumerate(items):
  y=214-i*12;line(147,y-4,404,y-4,HexColor('#D1DADB'),.18)
  for X,v in zip(positions,[a[0],a[1],fmt(a[4][0]),fmt(a[4][1]),'1']):text(X,y,v,10,ink)
 area=sum(math.prod(a[4]) for a in items);ratio=sum(a['w']*a['h'] for a in placed)/(SW*SH);text(150,100,f'Área das peças: {area/1e6:.4f} m²  |  Aproveitamento: {ratio:.1%}',12,ink,True);text(150,88,f'Serra: {p["kerf"]:g} mm  |  margem: {p["margin"]:g} mm  |  peças sem alocação: {len(missing)}',10,muted);text(150,76,'Verificar orientação do veio, esquadro, defeitos e recortes antes de serrar.',10,muted);text(150,64,'Plano não representa os retalhos reais do usuário.',10,muted);c.showPage();c.save()
 (out/'parametros.json').write_text(json.dumps(p,ensure_ascii=False,indent=2));(out/'verificacao.json').write_text(json.dumps({'solid_count':len(items),'step_reimport_solids':len(imported.Solids()),'step_reimport_volume_mm3':imported.Volume(),'bbox_mm':[bb.xlen,bb.ylen,bb.zlen],'intersection_pairs_with_volume':0,'dxf_dimension_count':len(rd.modelspace().query('DIMENSION')),'dxf_audit_errors':len(rd.audit().errors),'missing_parts':missing,'area_mm2':area,'status':'nominal; não liberado para fabricação'},ensure_ascii=False,indent=2))
if __name__=='__main__':main(json.loads(Path(sys.argv[1]).read_text()),sys.argv[2])
