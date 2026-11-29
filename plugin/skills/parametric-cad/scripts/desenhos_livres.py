"""Projeções de arestas visíveis OCP e prancha nominal de frente/seção do telhado."""
from paineis_livres import *
from cadquery.occ_impl.exporters.svg import getSVG
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
import cairosvg
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Patch, Circle

def render(parts,out):
    out=Path(out);shapes=validate(parts); camera=(1,-2,1.2); a=gp_Ax2(gp_Pnt(),gp_Dir(*camera)); angle=90-math.degrees(math.atan2(a.YDirection().Z(),a.XDirection().Z()))
    v=[(0,0,-65),(0,-95,0),(0,95,0),(-90,0,0),(90,0,0),(-65,0,110),(65,0,110)]
    groups=[('conjunto',[s for s,a in shapes])]
    if len(parts)==7: groups.append(('explodido',[s.translate(cq.Vector(k)) for (s,a),k in zip(shapes,v)]))
    for name,solids in groups:
        model=cq.Compound.makeCompound(solids).rotate((0,0,0),camera,angle)
        svg=getSVG(model,{'width':None,'height':650,'marginLeft':24,'marginTop':24,'showAxes':False,'showHidden':False,'projectionDir':camera,'strokeColor':(41,62,63)})
        (out/(name+'.svg')).write_text(svg);cairosvg.svg2png(bytestring=svg.encode(),write_to=str(out/(name+'.png')),background_color='white')

def technical(out,w=450,d=400,e=320,t=15,r=100,o=20,door=180):
    parts=house(w,d,e,t,r,o,door); s=2*r/w; q=t*math.sqrt(1+s*s); pitch=math.degrees(math.atan(s)); out=Path(out)
    fig,ax=plt.subplots(1,2,figsize=(13,7),gridspec_kw={'width_ratios':[1.2,1]});fig.patch.set_facecolor('#faf9f5')
    for a in ax:a.set_aspect('equal');a.axis('off');a.set_facecolor('#faf9f5')
    a=ax[0]
    def poly(a,v,fill):a.add_patch(Patch(v,closed=True,facecolor=fill,edgecolor='#364748',lw=1.5))
    def dim(a,x1,y1,x2,y2,label,dy=9):
        a.annotate('',(x2,y2),(x1,y1),arrowprops=dict(arrowstyle='<->',lw=.8,color='#335f64',shrinkA=0,shrinkB=0));a.text((x1+x2)/2,(y1+y2)/2+dy,label,fontsize=9,color='#335f64',ha='center',va='center',bbox=dict(facecolor='#faf9f5',edgecolor='none',pad=1))
    poly(a,parts[1]['profile'],'#dfc49a'); a.add_patch(Circle((w/2,t+door/2+20),door/2,facecolor='#faf9f5',edgecolor='#364748',lw=1.4));poly(a,[(0,0),(w,0),(w,t),(0,t)],'#b99c73');poly(a,parts[5]['profile'],'#b5cfc5');poly(a,parts[6]['profile'],'#b5cfc5');
    dim(a,0,-35,w,-35,f'{w:g}');dim(a,-o,-70,w+o,-70,f'{w+2*o:g} (com beiral)');dim(a,w+65,0,w+65,e+r+q,f'{e+r+q:.1f}',0);dim(a,w/2-door/2,t+door/2+20,w/2+door/2,t+door/2+20,f'Ø {door:g}',12)
    a.set_xlim(-95,w+115);a.set_ylim(-95,e+r+q+65);a.set_title('01   FRENTE · conjunto nominal',loc='left',fontsize=12,fontweight='bold',color='#264c4f')
    b=ax[1];poly(b,parts[5]['profile'],'#b5cfc5');poly(b,parts[6]['profile'],'#d9bc91');b.plot([w/2,w/2],[e+r-30,e+r+q+40],ls='--',lw=.7,color='#335f64');b.plot([0,w/2],[e,e],ls=':',lw=.8,color='#335f64');b.plot([0,0],[e-10,e+10],lw=.7,color='#335f64');b.text(w/5,e+8,f'{pitch:.2f}°',fontsize=12,color='#335f64');dim(b,0,e-36,w/2,e-36,f'{w/2:g}');dim(b,w/2+25,e,w/2+25,e+r,f'{r:g}',0);b.annotate(f'Espessura normal {t:g} mm',xy=(w*.12,e+s*w*.12+q/2),xytext=(0,e+r+q+45),arrowprops=dict(arrowstyle='->',color='#335f64'),fontsize=9,color='#335f64');b.set_xlim(-40,w+65);b.set_ylim(e-s*o-75,e+r+q+75);b.set_title('02   SEÇÃO DO TELHADO',loc='left',fontsize=12,fontweight='bold',color='#264c4f')
    fig.suptitle('CASINHA DE GATO   /   GEOMETRIA DE PAINÉIS',x=.06,y=.96,ha='left',fontsize=19,fontweight='bold',color='#264c4f');fig.text(.06,.90,'ATELIÊ & STEAM  •  REV. 07  •  MODELO PRELIMINAR',fontsize=10,color='#54716e');fig.text(.06,.06,'Unidades: mm  |  Cotas nominais  |  Sem escala de impressão  |  Fixações, ventilação e tolerâncias pendentes',fontsize=10,color='#54716e');fig.subplots_adjust(left=.05,right=.96,top=.82,bottom=.12,wspace=.24)
    fig.savefig(out/'prancha.png',dpi=170,facecolor=fig.get_facecolor());fig.savefig(out/'prancha.svg',facecolor=fig.get_facecolor());plt.close(fig)
if __name__=='__main__':
    out=Path(sys.argv[1]);render(house(),out);technical(out)
