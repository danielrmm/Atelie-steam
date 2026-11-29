"""Prancha de alocação de brutos, derivada do plano calculado. Não é instrução de operação de serra."""
import json, csv, tempfile, os, shutil
from pathlib import Path
from fabrication import plan_cut

def draw(plan, dest):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.patches import Rectangle, Patch
    from matplotlib.ticker import MultipleLocator
    boards=plan['boards']; n=max(1,len(boards));cols=min(2,n);rows=(n+cols-1)//cols
    fig=Figure(figsize=(11,3.8*rows+1.15),facecolor='#ffffff');FigureCanvasAgg(fig)
    fig.suptitle(f"Plano de aproveitamento · {plan['project_id']} / R{plan['revision']:03d}",fontsize=17,fontweight='bold',x=.05,ha='left',y=.98,color='#233e37')
    fig.text(.05,.935,f"{plan['placed']}/{plan['required']} brutos alocados  |  margem {plan['settings']['margin_mm']:g} mm  |  kerf {plan['settings']['kerf_mm']:g} mm  |  rendimento {plan['utilization_percent'] if plan['utilization_percent'] is not None else '—'}%",fontsize=10,color='#425751')
    for i,b in enumerate(boards):
        ax=fig.add_subplot(rows,cols,i+1);W,H=b['size_mm'];ax.add_patch(Rectangle((0,0),W,H,facecolor='#d5d5d5',edgecolor='#263d38',lw=1.1));
        for x,y,w,h in b['remainders_mm']:ax.add_patch(Rectangle((x,y),w,h,facecolor='#f3ecdb',edgecolor='#b8a78a',lw=.6))
        for p in b['placements']:
            x,y,w,h=p['rect_mm'];ax.add_patch(Rectangle((x,y),w,h,facecolor='#b2cfc2',edgecolor='#315e50',lw=.9));ax.text(x+w/2,y+h/2,p['id']+'\n'+f'{w:g} × {h:g}',ha='center',va='center',fontsize=8,color='#233e37',rotation=90 if h>2*w else 0,clip_on=True)
        for c in b['cuts']:
            x,y,w,h=c['parent'];k=c['kerf_mm'];a=c['at'];r=(a,y,k,h) if c['axis']=='x' else (x,a,w,k);ax.add_patch(Rectangle(r[:2],*r[2:],facecolor='#836d56',lw=0))
        ax.set_xlim(0,W);ax.set_ylim(H,0);ax.set_aspect('equal');ax.set_title(f"{b['id']} · {W:g} × {H:g} × {b['thickness_mm']:g} mm",loc='left',fontsize=11,fontweight='bold');ax.set_xlabel('mm',fontsize=8);ax.tick_params(labelsize=8,length=2);ax.xaxis.set_major_locator(MultipleLocator(200));ax.yaxis.set_major_locator(MultipleLocator(200))
    if not boards:fig.text(.5,.5,'Nenhuma peça alocada',ha='center',fontsize=15)
    fig.legend(handles=[Patch(facecolor='#b2cfc2',edgecolor='#315e50',label='Bruto'),Patch(facecolor='#f3ecdb',edgecolor='#b8a78a',label='Sobra candidata'),Patch(facecolor='#836d56',label='Kerf'),Patch(facecolor='#d5d5d5',label='Margem')],loc='lower center',bbox_to_anchor=(.5,.045),ncol=4,frameon=False,fontsize=9)
    fig.text(.05,.015,'Heurística de alocação retangular; conferir brutos, estoque, esquadrejamento e segurança. Não é trajetória de máquina.',fontsize=8,color='#425751')
    fig.subplots_adjust(left=.08,right=.96,top=.87,bottom=.12,hspace=.50,wspace=.28)
    for ext in ('png','svg'):fig.savefig(dest/f'plano-corte.{ext}',dpi=170,bbox_inches='tight',pad_inches=.18)

def export_cut_plan(project,inventory,assignments,root,**settings):
    plan=plan_cut(project,inventory,assignments,**settings);root=Path(root);root.mkdir(parents=True,exist_ok=True)
    dest=root/f"{plan['project_id']}-R{plan['revision']:03d}-estoque{plan['inventory_revision']:03d}-cortes"
    if dest.exists():raise FileExistsError('plano já exportado; use outro diretório para novas condições')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage=Path(tmp);(stage/'plano-corte.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
        with (stage/'alocacao.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f,delimiter=';');w.writerow(['Estoque','Peça','X mm','Y mm','A em X mm','B em Y mm','Rotacionada'])
            for b in plan['boards']:
                for p in b['placements']:w.writerow([b['id'],p['id'],*p['rect_mm'],p['rotated']])
        draw(plan,stage);dest.mkdir()
        try:
            for f in stage.iterdir():os.replace(f,dest/f.name)
        except Exception:shutil.rmtree(dest);raise
    return {'directory':str(dest),'plan':plan,'files':sorted(p.name for p in dest.iterdir())}
