"""Contornos do piloto dentado, 1:1 em mm no DXF; conferência de áreas contra BREP.
Não contém compensação de ferramenta ou definição de fixação do fundo/tampa."""
import sys, json, math
from pathlib import Path
import ezdxf
from shapely.geometry import box
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from marcenaria import storage_box
from componentes import dim

def profiles(W,D,H,t,g,n):
    h=H-2*t;f=h/n; result={}
    for id,l,parity in [('P02',W,1),('P03',W,1),('P04',D,0),('P05',D,0)]:
        poly=box(0,0,l,h)
        for i in range(n):
            if i%2!=parity:continue
            lo=max(0,i*f-g/2);hi=min(h,(i+1)*f+g/2)
            poly=poly.difference(box(0,lo,t,hi)).difference(box(l-t,lo,l,hi))
        assert poly.geom_type=='Polygon' and poly.is_valid
        result[id]=poly
    result['P01']=result['P06']=box(0,0,W,D)
    return result

def main(out):
    out=Path(out);parts,bom,p=storage_box();W,D,H,t,g,n=[p[k] for k in ['W','D','H','t','folga','faixas']];h=H-2*t;f=h/n;pf=profiles(W,D,H,t,g,n)
    # Compare the exact plane area of every contour to the volume of the corresponding CAD solid.
    err={id:abs(poly.area*t-dict(parts)[id].Volume()) for id,poly in pf.items()};assert max(err.values())<1e-5
    for id,poly in pf.items():
        doc=ezdxf.new('R2010');doc.units=4;doc.layers.new('CONTORNO');doc.modelspace().add_lwpolyline(list(poly.exterior.coords)[:-1],close=True,dxfattribs={'layer':'CONTORNO'});name=out/f'{id}-contorno.dxf';doc.saveas(name);check=ezdxf.readfile(name);assert check.units==4 and not check.audit().errors and list(check.modelspace())[0].closed
    fig,axes=plt.subplots(2,1,figsize=(10,8),layout='constrained');fig.suptitle('CAIXA ORGANIZADORA  /  DETALHES DE USINAGEM\nContornos nominais em mm • espessura 12 • revisão 0.6',fontsize=15,fontweight='bold',color='#244b47')
    for ax,id,l,title in zip(axes,['P02','P04'],[W,D],['P02 / P03 — Frente e traseira','P04 / P05 — Laterais']):
        ax.add_patch(Polygon(list(pf[id].exterior.coords),facecolor='#e4cba5' if id=='P02' else '#a7c8bd',edgecolor='#4c554f',lw=1.3));dim(ax,(0,h),(l,h),f'{l:g}',(0,15));dim(ax,(0,0),(0,h),f'{h:g}',(-20,0));dim(ax,(0,0),(t,0),f'{t:g}',(0,-12));ax.text(l*.5,h*.55,'7 faixas • passo nominal 136/7 mm',fontsize=9,ha='center',color='#244b47');ax.text(l*.5,h*.4,'Folga nominal de projeto: 0,2 mm',fontsize=9,ha='center',color='#244b47');ax.set(xlim=(-35,l+20),ylim=(-25,h+30),aspect='equal',title=title);ax.axis('off')
    for ext in ['png','svg']:fig.savefig(out/f'caixa-detalhes.{ext}',dpi=160,facecolor='white');plt.close(fig) if ext=='svg' else None
    (out/'verificacao-contornos.json').write_text(json.dumps({'unidade':'mm','contornos_fechados':len(pf),'DXF_auditados':len(pf),'erros_area_x_t_vs_CAD_mm3':err,'observacao':'sem compensação de fresa, raio interno, folga de processo ou programação CNC'},indent=2,ensure_ascii=False))
if __name__=='__main__':main(sys.argv[1])
