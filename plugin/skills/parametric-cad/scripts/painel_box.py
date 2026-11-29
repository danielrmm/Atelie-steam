#!/usr/bin/env python3
"""Deterministic nominal panel box, millimeters; no structural certification."""
import json, csv, math, sys, itertools
from pathlib import Path
from xml.sax.saxutils import escape

def generate(p):
    keys='width depth height thickness roof_width roof_depth door_width door_height stock_width stock_height kerf margin'.split()
    if any(type(p[k]) not in (int,float) or not math.isfinite(p[k]) or p[k]<=0 for k in keys): raise ValueError('Parâmetros devem ser positivos e finitos')
    W,D,H,t,RW,RD,A,B,SW,SH,k,m=(p[x] for x in keys)
    h=H-2*t; s=(W-A)/2
    if not (D>2*t and h>B>0 and W>A>0 and RW>=W and RD>=D and SW>2*m and SH>2*m): raise ValueError('Geometria incompatível')
    # name, origin, size, blank dimensions (length,width), grain as supplied
    items=[('P01','Piso',(0,0,0),(W,D,t),(W,D)),('P02','Teto',((W-RW)/2,(D-RD)/2,H-t),(RW,RD,t),(RW,RD)),('P03','Traseira',(0,D-t,t),(W,t,h),(W,h)),('P04','Lateral esquerda',(0,t,t),(t,D-2*t,h),(D-2*t,h)),('P05','Lateral direita',(W-t,t,t),(t,D-2*t,h),(D-2*t,h)),('P06','Frente esquerda',(0,0,t),(s,t,h),(s,h)),('P07','Frente direita',(W-s,0,t),(s,t,h),(s,h)),('P08','Travessa superior',(s,0,t+B),(A,t,h-B),(A,h-B))]
    for a,b in itertools.combinations(items,2):
        overlap=[min(a[2][i]+a[3][i],b[2][i]+b[3][i])-max(a[2][i],b[2][i]) for i in range(3)]
        if all(v>1e-8 for v in overlap): raise ValueError('Interferência: '+a[0]+' '+b[0])
    # shelf packing, no claim of optimality. Kerf between parts, stock boundary margin.
    if type(p.get('allow_rotation',False)) is not bool: raise ValueError('allow_rotation deve ser booleano')
    placed=[]; missing=[]; x=y=m; shelf=0
    for a in sorted(items,key=lambda a:(-a[4][1],-a[4][0],a[0])):
        l,w=a[4]; opts=[(l,w,False)]+([(w,l,True)] if p.get('allow_rotation',False) and l!=w else [])
        def fit(xx,yy): return next(((u,v,r) for u,v,r in opts if xx+u<=SW-m and yy+v<=SH-m),None)
        f=fit(x,y)
        if f is None and shelf:
            x=m;y+=shelf+k;shelf=0;f=fit(x,y)
        if f is None: missing.append(a[0]);continue
        u,v,r=f;placed.append(dict(id=a[0],x=x,y=y,w=u,h=v,rotated=r));x+=u+k;shelf=max(shelf,v)
    for a,b in itertools.combinations(placed,2):
        assert a['x']+a['w']+k<=b['x']+1e-8 or b['x']+b['w']+k<=a['x']+1e-8 or a['y']+a['h']+k<=b['y']+1e-8 or b['y']+b['h']+k<=a['y']+1e-8
    assert all(m<=a['x'] and m<=a['y'] and a['x']+a['w']<=SW-m and a['y']+a['h']<=SH-m for a in placed)
    return items,placed,missing

def write(p,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    items,placed,missing=generate(p)
    (out/'parametros.json').write_text(json.dumps(p,indent=2,ensure_ascii=False))
    with (out/'pecas.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['ID','Peça','Qtd','Comprimento mm','Largura mm','Espessura mm']);w.writerows((a[0],a[1],1,*a[4],p['thickness']) for a in items)
    # SCAD is editable and regenerates geometry for changed parameters
    scad='// mm; nominal, sem furos ou fixações.\n'+''.join(f'{v} = {p[k]};\n' for v,k in [('W','width'),('D','depth'),('H','height'),('t','thickness'),('RW','roof_width'),('RD','roof_depth'),('A','door_width'),('B','door_height')])+'''h=H-2*t; s=(W-A)/2;
assert(D>2*t && h>B && W>A && RW>=W && RD>=D && t>0);
module painel(p,d){translate(p) cube(d);}
union(){
 painel([0,0,0],[W,D,t]); // P01
 painel([(W-RW)/2,(D-RD)/2,H-t],[RW,RD,t]); // P02
 painel([0,D-t,t],[W,t,h]); // P03
 painel([0,t,t],[t,D-2*t,h]); // P04
 painel([W-t,t,t],[t,D-2*t,h]); // P05
 painel([0,0,t],[s,t,h]); // P06
 painel([W-s,0,t],[s,t,h]); // P07
 painel([s,0,t+B],[A,t,h-B]); // P08
}
'''
    (out/'modelo.scad').write_text(scad)
    W,D,H,t,RW,RD,A,B=(p[x] for x in ('width','depth','height','thickness','roof_width','roof_depth','door_width','door_height'))
    def rect(x,y,w,h,fill='#e5d4b6',stroke='#263238'): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>'
    def txt(x,y,s,size=13,anchor='start'):return f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="#233b40" text-anchor="{anchor}">{escape(str(s))}</text>'
    def line(x,y,x2,y2):return f'<path d="M{x} {y} L{x2} {y2}" stroke="#426a75" fill="none" stroke-width="1"/>'
    def dim(x1,y1,x2,y2,label):
        return line(x1,y1,x2,y2)+line(x1-3,y1-3,x1+3,y1+3)+line(x2-3,y2-3,x2+3,y2+3)+txt((x1+x2)/2+(10 if x1==x2 else 0),(y1+y2)/2-5,label,12,'start' if x1==x2 else 'middle')
    s=min(0.63,290/max(W,D,H,RW,RD)); X=65; Y=120; X2=450; Z=Y+H*s; u=(W-A)/2
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="880" height="710" viewBox="0 0 880 710">',rect(0,0,880,710,'#fff','#fff'),txt(35,38,'ATELIÊ & STEAM  /  CASINHA — PILOTO 01',21),txt(35,62,'Vistas ortogonais • cotas em mm • escala gráfica não normativa • Rev. 0.1',13),txt(X,99,'FRENTE',15),txt(X2,99,'LATERAL DIREITA',15)]
    svg += [rect(X,Z-t*s,W*s,t*s),rect(X,Z-(H-t)*s,u*s,(H-2*t)*s),rect(X+(W-u)*s,Z-(H-t)*s,u*s,(H-2*t)*s),rect(X+u*s,Z-(H-t)*s,A*s,(H-2*t-B)*s),rect(X+(W-RW)*s/2,Y,RW*s,t*s),dim(X,Z+22,X+W*s,Z+22,W),dim(X+W*s+20,Y,X+W*s+20,Z,H),dim(X+u*s,Z-t*s-16,X+(u+A)*s,Z-t*s-16,A),dim(X+u*s+12,Z-t*s-B*s,X+u*s+12,Z-t*s,B),txt(X+u*s+20,Z-t*s-B*s-6,'P08',11),rect(X2,Z-t*s,D*s,t*s),rect(X2,Z-(H-t)*s,D*s,(H-2*t)*s),rect(X2+(D-RD)*s/2,Y,RD*s,t*s),dim(X2,Z+22,X2+D*s,Z+22,D),dim(X2+D*s+20,Y,X2+D*s+20,Z,H)]
    y3=425; svg += [txt(X,y3-18,'PLANTA — TETO',15),rect(X+(W-RW)*s/2,y3,RW*s,RD*s),dim(X+(W-RW)*s/2,y3-8,X+(W+RW)*s/2,y3-8,RW),dim(X+(W+RW)*s/2+14,y3,X+(W+RW)*s/2+14,y3+RD*s,RD),txt(450,425,'NOTAS DE PROJETO',15),txt(450,453,f'Espessura nominal: {t} mm'),txt(450,475,'Teto sobreposto; piso inteiro.'),txt(450,497,'Entrada sem soleira adicional.'),txt(450,519,'Fixações e ventilação a definir.'),txt(450,541,'Estoque real não medido.'),txt(450,563,'Não liberar para corte.'),'</svg>']
    (out/'vistas.svg').write_text(''.join(svg))
    SW,SH=p['stock_width'],p['stock_height']; sc=min(650/SW,850/SH); sx=40;sy=100
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="1010" viewBox="0 0 760 1010">',rect(0,0,760,1010,'#fff','#fff'),txt(35,38,'PLANO DE CORTE — ESTOQUE HIPOTÉTICO',20),txt(35,62,f'{SW} × {SH} mm | kerf {p["kerf"]} mm | margem {p["margin"]} mm | sem garantia de ótimo'),rect(sx,sy,SW*sc,SH*sc,'#f5f1e9')]
    for a in placed:
        xx,yy,ww,hh=[a[z]*sc for z in ('x','y','w','h')];svg +=[rect(sx+xx,sy+yy,ww,hh,'#bdd9ce'),txt(sx+xx+ww/2,sy+yy+min(hh/2,15),a['id'],11,'middle')]
    svg+=[txt(40,980,'Peças não alocadas: '+(', '.join(missing) if missing else 'nenhuma')), '</svg>'];(out/'corte.svg').write_text(''.join(svg))
    data={'count':len(items),'volume_mm3':sum(math.prod(a[3]) for a in items),'bounding_box_mm':[RW,RD,H],'area_mm2':sum(math.prod(a[4]) for a in items),'placed':placed,'unplaced':missing,'nominal_overlap':False,'stock_utilization':sum(a['w']*a['h'] for a in placed)/(SW*SH),'warning':'Geometria nominal; estoque hipotético; não valida resistência, fixações, ventilação ou segurança.'}
    (out/'verificacao.json').write_text(json.dumps(data,indent=2,ensure_ascii=False));return data
if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('uso: painel_box.py parametros.json pasta_saida')
    print(json.dumps(write(json.loads(Path(sys.argv[1]).read_text()),sys.argv[2]),ensure_ascii=False))
