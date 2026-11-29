"""Ateliê 0.5: modelos demonstrativos em mm. Não dimensiona resistência.
Requer cadquery, ezdxf, numpy, shapely, matplotlib. CLI: python componentes.py saida [parametros.json].
"""
import json, math, sys
from pathlib import Path
import cadquery as cq
import ezdxf
import numpy as np
from shapely.geometry import Polygon
from shapely.affinity import rotate, translate
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPolygon, Rectangle, Circle

DEFAULT={'joint':{'t':18,'depth':6,'clearance':0.3,'height':120,'length':150,'width':100,'z':50},'panel':{'w':220,'h':160,'t':12,'opening':90,'hole':4.5,'margin':20},'gear':{'m':2,'z1':20,'z2':40,'alpha':20,'thickness':6,'bore':6,'thin':0.15}}

def require(ok,msg):
    if not ok: raise ValueError(msg)
def box(x,y,z,a,b,c):
    return cq.Solid.makeBox(a,b,c,cq.Vector(x,y,z))
def overlap(a,b): return max(0,a.intersect(b).Volume())
def export_check(parts,path):
    ass=cq.Assembly()
    for name,part in parts: ass.add(part,name=name)
    ass.save(str(path))
    ss=cq.importers.importStep(str(path)).solids().vals()
    require(len(ss)==len(parts),'Número de sólidos após STEP')
    require(all(s.isValid() for s in ss),'STEP inválido')
    original=sum(p.Volume() for _,p in parts); imported=sum(s.Volume() for s in ss)
    require(abs(original-imported)<max(1e-3,original*1e-7),'Volume STEP divergiu')
    return {'solidos':len(ss),'volume_mm3':round(imported,3),'validos':True}

def joint(p,kind):
    t,d,c,H,L,W,z=[float(p[k]) for k in ['t','depth','clearance','height','length','width','z']]
    require(all(math.isfinite(v) for v in [t,d,c,H,L,W,z]),'Parâmetros finitos')
    require(t>0 and 0<d<t and 0<=c<t/4 and H>t+c and L>d and W>0 and 0<z<H-t-c,'Junta fora dos limites')
    wall=box(0,0,0,t,W,H)
    if kind=='topo': x=t; zz=z
    elif kind=='rasgo':
        wall=wall.cut(box(t-d,0,z,d,W,t+c)); x=t-d; zz=z+c/2
    elif kind=='rebaixo':
        wall=wall.cut(box(t-d,0,H-t-c,d,W,t+c)); x=t-d; zz=H-t-c/2
    else: raise ValueError('Tipo desconhecido')
    shelf=box(x,0,zz,L,W,t)
    require(wall.isValid() and shelf.isValid(),'Sólido inválido')
    require(overlap(wall,shelf)<1e-6,'Interferência na junta')
    expected=t*W*H-(0 if kind=='topo' else d*W*(t+c))
    require(abs(wall.Volume()-expected)<1e-6,'Volume de rasgo divergente')
    return wall,shelf,{'tipo':kind,'espessura_mm':t,'profundidade_mm':0 if kind=='topo' else d,'parede_residual_mm':t if kind=='topo' else t-d,'folga_total_mm':0 if kind=='topo' else c,'interferencia_mm3':0,'volume_removido_mm3':round(t*W*H-wall.Volume(),6),'x_insercao':x,'z_insercao':zz}

def panel(p):
    w,h,t,D,b,e=[float(p[k]) for k in ['w','h','t','opening','hole','margin']]
    require(all(math.isfinite(v) and v>0 for v in [w,h,t,D,b,e]),'Dimensão inválida')
    require(D<min(w,h) and e>b/2 and e<min(w,h)/2 and min(w-2*e,h-2*e)>b,'Furos fora dos limites')
    centers=[(e,e),(w-e,e),(w-e,h-e),(e,h-e)]
    require(all(math.hypot(x-w/2,y-h/2)>(D+b)/2 for x,y in centers),'Furos sobrepostos')
    solid=box(0,0,0,w,h,t)
    for x,y,r in [(w/2,h/2,D/2)]+[(x,y,b/2) for x,y in centers]:
        solid=solid.cut(cq.Solid.makeCylinder(r,t,cq.Vector(x,y,0)))
    expected=(w*h-math.pi*(D/2)**2-4*math.pi*(b/2)**2)*t
    require(solid.isValid() and abs(solid.Volume()-expected)<1e-5,'Volume ou geometria de painel inválido')
    return solid,centers,{'furos':5,'volume_mm3':round(solid.Volume(),3),'volume_removido_mm3':round(w*h*t-solid.Volume(),3)}

def gear_profile(m,z,alpha,thin):
    # Perfil evolvente amostrado; transição radial na raiz, sem trocoide/filete.
    r=m*z/2; rb=r*math.cos(alpha); ra=r+m; rf=r-1.25*m
    half=math.pi/(2*z)-thin/(2*r)
    inv=lambda a: math.tan(a)-a
    require(half>0 and rf>0,'Dente inválido')
    angle=lambda R:half+inv(alpha)-inv(math.acos(min(1,rb/R)))
    r0=max(rb,rf); a0=angle(r0); at=angle(ra); pitch=2*math.pi/z
    require(0<at<a0<pitch/2,'Geometria de dente inválida')
    points=[]
    def put(R,a): points.append((R*math.cos(a),R*math.sin(a)))
    for i in range(z):
        a=i*pitch
        # arco de raiz desde o espaço entre dentes até a base da evolvente
        for theta in np.linspace(-pitch/2,-a0,5,endpoint=False): put(rf,a+theta)
        put(rf,a-a0)
        for R in np.linspace(r0,ra,10):
            if abs(R-rf)>1e-9: put(R,a-angle(R))
        for theta in np.linspace(-at,at,6)[1:]: put(ra,a+theta)
        for R in np.linspace(ra,r0,10)[1:]:
            if abs(R-rf)>1e-9: put(R,a+angle(R))
        put(rf,a+a0)
        for theta in np.linspace(a0,pitch/2,5)[1:-1]: put(rf,a+theta)
    poly=Polygon(points)
    require(poly.is_valid and poly.area>0,'Perfil inválido')
    return points,poly,{'primitivo':r,'base':rb,'externo':ra,'raiz':rf}

def gears(p,check_motion=True):
    m,alpha,t,b,thin=[float(p[k]) for k in ['m','alpha','thickness','bore','thin']]
    z1,z2=p['z1'],p['z2']
    require(all(math.isfinite(v) for v in [m,alpha,t,b,thin]) and m>0 and t>0 and b>0 and 0<=thin<m/3,'Parâmetros de engrenagem inválidos')
    require(alpha==20 and all(isinstance(z,int) and 18<=z<=80 for z in [z1,z2]),'Protótipo: 20 graus e 18–80 dentes inteiros')
    pts1,poly1,r1=gear_profile(m,z1,math.radians(alpha),thin); pts2,poly2,r2=gear_profile(m,z2,math.radians(alpha),thin)
    require(b/2<min(r1['raiz'],r2['raiz'])-m,'Furo compromete raiz')
    center=m*(z1+z2)/2; phase=math.pi-math.pi/z2
    def solid(points):
        return cq.Workplane('XY').polyline(points).close().extrude(t).cut(cq.Workplane('XY').circle(b/2).extrude(t)).val()
    s1=solid(pts1);s2=solid(pts2).rotate((0,0,0),(0,0,1),math.degrees(phase)).translate((center,0,0))
    require(s1.isValid() and s2.isValid(),'Engrenagem CAD inválida')
    samples=[]
    if check_motion:
        for a in np.linspace(0,2*math.pi/z1,25):
            A=rotate(poly1,a,origin=(0,0),use_radians=True)
            B=translate(rotate(poly2,phase-a*z1/z2,origin=(0,0),use_radians=True),center,0)
            samples.append(A.intersection(B).area)
    # Não confundir verificação amostrada de perfis com simulação dinâmica.
    return (s1,s2), (pts1,pts2), (r1,r2), {'centros_mm':center,'reducao':z2/z1,'sentidos':'opostos','amostras':len(samples),'maior_interferencia_mm2':round(max(samples,default=0),8),'fase_g2_graus':math.degrees(phase),'perfil':'evolvente poligonal aproximada; raiz radial sem filete'}

def savefig(fig,path):
    fig.savefig(str(path)+'.png',dpi=180,bbox_inches='tight',facecolor='white')
    fig.savefig(str(path)+'.svg',bbox_inches='tight',facecolor='white');plt.close(fig)
def dim(ax,a,b,label,offset=(0,0)):
    a=np.array(a);b=np.array(b);o=np.array(offset);aa=a+o;bb=b+o
    ax.plot([a[0],aa[0]],[a[1],aa[1]],color='#58727c',lw=.65);ax.plot([b[0],bb[0]],[b[1],bb[1]],color='#58727c',lw=.65)
    ax.annotate('',xy=bb,xytext=aa,arrowprops=dict(arrowstyle='<->',color='#365766',lw=.8,shrinkA=0,shrinkB=0)); mid=(aa+bb)/2
    ax.text(*mid,label,ha='center',va='center',fontsize=9,color='#244a58',bbox=dict(facecolor='white',edgecolor='none',pad=1.4))
def drawing_joint(p,results,out):
    t,d,c,H,L,W,z=[float(p[k]) for k in ['t','depth','clearance','height','length','width','z']]
    fig,axes=plt.subplots(1,3,figsize=(14,5.2),layout='constrained')
    for ax,(name,r) in zip(axes,results.items()):
        x=r['x_insercao'];zz=r['z_insercao'];g=H-t-c if name=='rebaixo' else z
        outline=[(0,0),(t,0),(t,H),(0,H)] if name=='topo' else ([(0,0),(t,0),(t,g),(t-d,g),(t-d,g+t+c),(t,g+t+c),(t,H),(0,H)] if name=='rasgo' else [(0,0),(t,0),(t,g),(t-d,g),(t-d,H),(0,H)])
        ax.add_patch(MPolygon(outline,closed=True,fc='#d3ae7a',ec='#4d4133',lw=1.5,hatch='//'))
        ax.add_patch(Rectangle((x,zz),L,t,fc='#a7c8bd',ec='#3d6159',lw=1.5))
        dim(ax,(0,H),(t,H),f'{t:g}',(0,14));dim(ax,(x,zz),(x+L,zz),f'{L:g}',(0,-16));dim(ax,(x+L,zz),(x+L,zz+t),f'{t:g}',(12,0))
        if name!='topo':
            ax.annotate(f'Usinagem: {d:g} mm',xy=(t-d,g),xytext=(t+22,g-37),fontsize=9,color='#244a58',arrowprops=dict(arrowstyle='->',color='#365766',lw=.8)); ax.text(t+5,H+27,f'Folga nominal: {c:g} mm',fontsize=9)
        ax.set(title={'topo':'01 · Junta de topo','rasgo':'02 · Rasgo passante','rebaixo':'03 · Rebaixo de borda'}[name],aspect='equal',xlim=(-12,L+t+32),ylim=(-12,H+40)); ax.axis('off')
    fig.suptitle('JUNTAS DE PAINÉIS | corte X–Z · mm · desenho preliminar',fontsize=15,fontweight='bold',x=.02,ha='left')
    savefig(fig,out/'juntas-cotadas')
def drawing_panel(p,centers,out):
    w,h,t,D,b,e=[p[k] for k in ['w','h','t','opening','hole','margin']];fig,ax=plt.subplots(figsize=(9,7),layout='constrained')
    ax.add_patch(Rectangle((0,0),w,h,fc='#dfc7a0',ec='#3f4544',lw=1.7))
    for x,y,r in [(w/2,h/2,D/2)]+[(x,y,b/2) for x,y in centers]:
        ax.add_patch(Circle((x,y),r,fc='white',ec='#3f4544',lw=1.2));ax.plot([x-5,x+5],[y,y],color='#608090',lw=.7);ax.plot([x,x],[y-5,y+5],color='#608090',lw=.7)
    dim(ax,(0,h),(w,h),f'{w:g}',(0,16));dim(ax,(0,0),(0,h),f'{h:g}',(-17,0));dim(ax,(w/2-D/2,h/2),(w/2+D/2,h/2),f'Ø {D:g}')
    dim(ax,(0,0),(e,0),f'{e:g}',(0,-16))
    ax.annotate(f'4 × Ø {b:g}\ncentros a {e:g} das bordas',xy=centers[2],xytext=(w*.68,h+31),ha='center',fontsize=10,arrowprops=dict(arrowstyle='->',color='#365766'))
    ax.set(xlim=(-35,w+35),ylim=(-35,h+55),aspect='equal');ax.axis('off');ax.set_title(f'PAINEL USINADO | esp. {t:g} mm · vista frontal · mm',loc='left',fontweight='bold');savefig(fig,out/'painel-cotado')
def drawing_gears(p,pts,radii,report,out):
    fig,ax=plt.subplots(figsize=(10,5.8),layout='constrained');c=report['centros_mm'];phase=math.radians(report['fase_g2_graus'])
    for points,r,(x,ang),color in zip(pts,radii,[(0,0),(c,phase)],['#a7c8bd','#dfc7a0']):
        poly=translate(rotate(Polygon(points),ang,origin=(0,0),use_radians=True),x,0);ax.add_patch(MPolygon(np.asarray(poly.exterior.coords),fc=color,ec='#344c50',lw=.8));ax.add_patch(Circle((x,0),p['bore']/2,fc='white',ec='#344c50'));ax.add_patch(Circle((x,0),r['primitivo'],fc='none',ec='#527787',linestyle='--',lw=.8));ax.plot(x,0,'+',color='#344c50')
    off=max(r['externo'] for r in radii)+12;dim(ax,(0,0),(c,0),f'{c:g} mm',(0,-off));ax.text(0,0+p['bore']/2+7,f'{p["z1"]} dentes',ha='center',fontsize=11);ax.text(c,0+p['bore']/2+7,f'{p["z2"]} dentes',ha='center',fontsize=11)
    ax.set(aspect='equal',xlim=(-radii[0]['externo']-6,c+radii[1]['externo']+6),ylim=(-off-8,off));ax.axis('off');ax.set_title(f'ENGRENAGENS | m={p["m"]:g} mm · 20° · redução {report["reducao"]:g}:1\nPerfil evolvente aproximado; sem validação de carga, raiz ou desgaste',loc='left',fontweight='bold');savefig(fig,out/'engrenagens-cotadas')
def dxf_panel(p,centers,path):
    doc=ezdxf.new('R2010');doc.units=4;ms=doc.modelspace();doc.layers.new('CONTORNO');doc.layers.new('FUROS');w,h=p['w'],p['h'];ms.add_lwpolyline([(0,0),(w,0),(w,h),(0,h)],close=True,dxfattribs={'layer':'CONTORNO'});ms.add_circle((w/2,h/2),p['opening']/2,dxfattribs={'layer':'FUROS'})
    for pt in centers:ms.add_circle(pt,p['hole']/2,dxfattribs={'layer':'FUROS'})
    doc.saveas(path); reread=ezdxf.readfile(path);require(not reread.audit().errors and reread.units==4 and len(reread.modelspace().query('CIRCLE'))==5,'DXF inválido');return {'circulos':5,'contornos':1,'unidade':'mm','erros':0}

def main(out,params):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);report={'status':'preliminar; ensaio físico e dimensionamento de resistência não realizados','juntas':{}}
    for kind in ['topo','rasgo','rebaixo']:
        a,b,r=joint(params['joint'],kind);r['step']=export_check([('P01',a),('P02',b)],out/f'junta-{kind}.step');report['juntas'][kind]=r
    solid,centers,r=panel(params['panel']);r['step']=export_check([('P01',solid)],out/'painel.step');r['dxf']=dxf_panel(params['panel'],centers,out/'painel-contornos.dxf');report['painel']=r
    ss,pts,radii,r=gears(params['gear']);r['step']=export_check([('G01',ss[0]),('G02',ss[1])],out/'engrenagens.step');report['engrenagens']=r
    drawing_joint(params['joint'],report['juntas'],out);drawing_panel(params['panel'],centers,out);drawing_gears(params['gear'],pts,radii,r,out)
    (out/'parametros.json').write_text(json.dumps(params,indent=2,ensure_ascii=False));(out/'verificacao.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));return report
if __name__=='__main__':
    main(sys.argv[1],json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv)>2 else DEFAULT)
