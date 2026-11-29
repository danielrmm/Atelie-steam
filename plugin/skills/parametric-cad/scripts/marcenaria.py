"""Biblioteca 0.6: juntas e caixa paramétricas em mm; sem validação de resistência."""
import math,json,csv,itertools,sys
from pathlib import Path
import cadquery as cq
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from componentes import box,joint,export_check

def req(ok,msg):
    if not ok:raise ValueError(msg)
def prism(pts,vec):
    return cq.Solid.extrudeLinear(cq.Wire.makePolygon([cq.Vector(*p) for p in pts],close=True),[],cq.Vector(*vec))
def cyl(r,l,p):return cq.Solid.makeCylinder(r,l,cq.Vector(*p),cq.Vector(1,0,0))
def validate(parts):
    req(all(s.isValid() and len(s.Solids())==1 and s.Volume()>0 for _,s in parts),'Sólido inválido')
    v=max([a.intersect(b).Volume() for (_,a),(_,b) in itertools.combinations(parts,2)],default=0)
    req(v<1e-5,f'Interferência: {v}')
    return {'solidos':len(parts),'interferencia_mm3':round(v,8),'volume_mm3':round(sum(s.Volume() for _,s in parts),5)}
def build(k,t=18,g=.2):
    req(math.isfinite(t) and 10<=t<=30 and math.isfinite(g) and 0<=g<=1,'Faixa: 10–30 mm; folga 0–1 mm')
    L=6*t;H=5*t;w=3*t;d=t/3;p={'t':t,'folga':g};extras=[]
    if k in ['topo','rasgo','rebaixo']:
        a,b,m=joint(dict(t=t,depth=d,clearance=g,height=H,length=L,width=w,z=2*t),k);p.update(m)
    elif k=='meia-madeira':
        a=box(0,0,0,L,w,t).cut(box(L-w-g,0,t/2,w+g,w,t/2));b=box(L-w,0,0,L,w,t).cut(box(L-w,0,0,w+g,w,t/2));p.update(profundidade=t/2,sobreposicao=w)
    elif k=='cavilhas':
        dia=t/3;e=t*.8;a=box(0,0,0,L,w,t);b=box(L,0,0,L,w,t)
        for i,y in enumerate([w/4,3*w/4],1):
            a=a.cut(cyl((dia+g)/2,e+.5,(L-e-.5,y,t/2)));b=b.cut(cyl((dia+g)/2,e+.5,(L,y,t/2)));extras.append((f'C{i}',cyl(dia/2,2*e,(L-e,y,t/2))))
        p.update(diametro_cavilha=dia,comprimento_cavilha=2*e,diametro_furo=dia+g,profundidade_furo=e+.5,distancia_centros=w/2)
    elif k=='espiga':
        z=2*t;tw=t/3;y=(w-tw)/2
        a=box(0,0,0,t,w,H).cut(box(0,y-g/2,z-g/2,t,tw+g,t+g));b=box(t,(w-t)/2,z,L,t,t).fuse(box(0,y,z,t,tw,t)).clean();p.update(largura_espiga=tw,altura_espiga=t,comprimento_espiga=t)
    elif k=='dentado':
        a=box(0,0,0,L,t,H);b=box(0,0,0,t,L,H);n=5;f=H/n
        for i in range(n):
            lo=max(0,i*f-g/2);hi=min(H,(i+1)*f+g/2);tool=box(0,0,lo,t,t,hi-lo)
            if i%2==0:b=b.cut(tool)
            else:a=a.cut(tool)
        p.update(faixas=n,passo=f,altura=H)
    elif k=='andorinha':
        depth=.45*t;narrow=.75*t;wide=1.15*t;z=2*t
        def outline(pad):return [(t,0,z-narrow/2-pad),(t-depth,0,z-wide/2-pad),(t-depth,0,z+wide/2+pad),(t,0,z+narrow/2+pad)]
        a=box(0,0,0,t,w,H).cut(prism(outline(g/2),(0,w,0)));b=box(t,0,z-t/2,L,w,t).fuse(prism(outline(0),(0,w,0))).clean();p.update(profundidade=depth,boca=narrow,fundo=wide,nota='Andorinha deslizante pelo eixo Y, não de canto')
    elif k=='meia-esquadria':
        a=prism([(0,0,0),(L,0,0),(L,t,0),(t,t,0)],(0,0,H));b=prism([(0,0,0),(t,t,0),(t,L,0),(0,L,0)],(0,0,H));p.update(angulo_graus=45,folga=0)
    elif k=='parafuso':
        D=t*.25;head=D*1.7;hh=D*.5;a=box(0,0,0,t,w,H);b=box(t,0,t,L,w,t)
        for i,y in enumerate([w/4,3*w/4],1):
            a=a.cut(cyl(D/2,t,(0,y,1.5*t)));b=b.cut(cyl(D/2,t,(t,y,1.5*t)));extras.append((f'F{i}',cyl(D/2,2*t,(0,y,1.5*t)).fuse(cyl(head/2,hh,(-hh,y,1.5*t))).clean()))
        p.update(diametro_envelope=D,comprimento_envelope=2*t,diametro_cabeca=head,nota='Envelope sem rosca; NÃO é diâmetro piloto ou recomendação de fabricação')
    else:raise ValueError(k)
    return [('A',a.clean()),('B',b.clean())]+extras,p

def storage_box(W=320,D=240,H=160,t=12,g=.2,n=7):
    req(all(math.isfinite(x) for x in (W,D,H,t,g)) and 6<=t<=25 and min(W,D)>4*t and H>4*t and 0<=g<=1 and type(n)==int and 3<=n<=15 and n%2==1,'Dimensões ou contagem inválidas')
    h=H-2*t;f=h/n;req(f>2*g+3,'Dentes estreitos')
    walls=[box(0,0,t,W,t,h),box(0,D-t,t,W,t,h),box(0,0,t,t,D,h),box(W-t,0,t,t,D,h)]
    for i in range(n):
        lo=t+max(0,i*f-g/2);hi=t+min(h,(i+1)*f+g/2)
        for xi,x in enumerate((0,W-t)):
            for yi,y in enumerate((0,D-t)):
                idx=2+xi if i%2==0 else yi;walls[idx]=walls[idx].cut(box(x,y,lo,t,t,hi-lo))
    parts=[('P01',box(0,0,0,W,D,t))]+[(f'P{i+2:02}',s.clean()) for i,s in enumerate(walls)]+[('P06',box(0,0,H-t,W,D,t))]
    bom=[('P01','Fundo',W,D,t),('P02','Frente',W,h,t),('P03','Traseira',W,h,t),('P04','Lateral E',D,h,t),('P05','Lateral D',D,h,t),('P06','Tampa apoiada',W,D,t)]
    return parts,bom,dict(W=W,D=D,H=H,t=t,folga=g,faixas=n,passo=f,nota='Tampa apoiada sem retenção; fixação do fundo e segurança de uso pendentes')
NAMES={'topo':'Topo','rasgo':'Rasgo passante','rebaixo':'Rebaixo','meia-madeira':'Meia-madeira','cavilhas':'Cavilhas','espiga':'Espiga passante','dentado':'Dentado de canto','andorinha':'Andorinha deslizante','meia-esquadria':'Meia-esquadria','parafuso':'Parafuso (envelope)'}
COLORS=['#d7b98a','#88b5aa','#9aa4a5','#9aa4a5','#88b5aa','#e6cfa9']
def render(ax,parts,explode=False):
    bounds=[]; triangles=[]; colors=[]
    for i,(name,s) in enumerate(parts):
        shift=np.zeros(3)
        if explode:
            if len(parts)==6:shift=np.array([(0,0,-35),(0,-35,0),(0,35,0),(-35,0,0),(35,0,0),(0,0,60)][i])
            elif i==1:shift=np.array([45,15,15])
            elif i>=2:shift=np.array([0,0,25])
        vs,fs=s.tessellate(.6,.2);arr=np.array([v.toTuple() for v in vs])+shift;bounds.extend(arr)
        tri=arr[np.array(fs)]; normals=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-10); light=.64+.36*np.maximum(0,normals@np.array([.3,-.5,.8124])); color=np.array(matplotlib.colors.to_rgb(COLORS[i%len(COLORS)]));triangles.extend(tri); colors.extend(light[:,None]*color)
    ax.add_collection3d(Poly3DCollection(np.array(triangles),facecolors=colors,edgecolors='none'))
    q=np.array(bounds);lo=q.min(0);hi=q.max(0);span=hi-lo;pad=max(span)*.06
    ax.set_xlim(lo[0]-pad,hi[0]+pad);ax.set_ylim(lo[1]-pad,hi[1]+pad);ax.set_zlim(lo[2]-pad,hi[2]+pad);ax.set_box_aspect(span+2*pad);ax.view_init(24,-62);ax.set_axis_off();ax.set_proj_type('ortho')
def gallery(models,out):
    fig=plt.figure(figsize=(14,13),facecolor='#f7f8f5',layout='constrained');fig.suptitle('ATELIÊ & STEAM  /  BIBLIOTECA DE JUNTAS 0.6\nGeometria CAD • vistas separadas • sem escala',fontsize=18,fontweight='bold',color='#244b47')
    for i,(k,parts) in enumerate(models.items(),1):
        ax=fig.add_subplot(4,3,i,projection='3d',facecolor='#f7f8f5');render(ax,parts,True);ax.set_title(f'{i:02} | {NAMES[k]}',fontsize=12,fontweight='bold',color='#244b47')
    fig.savefig(out/'catalogo.png',dpi=140);plt.close(fig)
def box_sheet(parts,bom,p,out):
    fig=plt.figure(figsize=(12,7.5),facecolor='#f7f8f5',layout='constrained');fig.suptitle('CAIXA ORGANIZADORA  /  PROJETO PRELIMINAR\n320 × 240 × 160 mm • dentes de canto • sem escala',fontsize=17,fontweight='bold',color='#244b47')
    for i,exp in enumerate([False,True],1):
        ax=fig.add_subplot(2,2,i,projection='3d',facecolor='#f7f8f5');render(ax,parts,exp);ax.set_title('Conjunto' if not exp else 'Vista explodida',fontsize=12,fontweight='bold')
    ax=fig.add_subplot(2,1,2);ax.axis('off');tb=ax.table(cellText=[[id,n,f'{a:g} × {b:g} × {t:g}'] for id,n,a,b,t in bom],colLabels=['ID','Componente','Bruto (mm)'],loc='center',cellLoc='left',colWidths=[.12,.43,.34]);tb.auto_set_font_size(False);tb.set_fontsize(11);tb.scale(1,1.5)
    for (r,c),cell in tb.get_celld().items():cell.set_edgecolor('#d0d9d3');cell.set_facecolor('#dcebe4' if r==0 else '#fff');cell.set_text_props(color='#263d3a',weight='bold' if r==0 else 'normal')
    fig.savefig(out/'caixa.png',dpi=150);plt.close(fig)
def main(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);models={};report={};tests=[]
    for k in NAMES:
        parts,p=build(k);v=validate(parts);v.update(export_check(parts,out/f'{k}.step'));models[k]=parts;report[k]={'parametros':p,'verificacao':v};tests.append(k+' nominal')
        for t,g in [(12,0),(24,.4)]:validate(build(k,t,g)[0]);tests.append(f'{k} {t}/{g}')
    parts,bom,p=storage_box();v=validate(parts);v.update(export_check(parts,out/'caixa.step'));report['caixa']={'parametros':p,'verificacao':v};tests.append('caixa nominal')
    for args in [(250,180,120,9,0,5),(450,320,210,18,.4,9)]:validate(storage_box(*args)[0]);tests.append(f'caixa {args}')
    for fn in [lambda:build('cavilhas',0,.2),lambda:build('dentado',18,-.1),lambda:storage_box(n=4),lambda:storage_box(W=20),lambda:storage_box(t=0)]:
        try:fn();raise AssertionError('Entrada inválida aceita')
        except ValueError:tests.append('rejeição de entrada inválida')
    with (out/'caixa-pecas.csv').open('w',newline='',encoding='utf-8-sig') as f:
        cw=csv.writer(f);cw.writerow(['ID','Peça','Comprimento_mm','Largura_mm','Espessura_mm']);cw.writerows(bom)
    gallery(models,out);box_sheet(parts,bom,p,out)
    (out/'verificacao.json').write_text(json.dumps({'status':'Verificação geométrica apenas','modelos':report,'testes':[{'caso':x,'aprovado':True} for x in tests]},ensure_ascii=False,indent=2))
    print('PASS',len(tests),len(report),sum(r['verificacao']['solidos'] for r in report.values()))
if __name__=='__main__':main(sys.argv[1])
