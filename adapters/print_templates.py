"""Vector A4 tiles of nominal CAD extrusion profiles, never toolpaths."""
import math,json,hashlib,tempfile,os
from pathlib import Path
from connections import fingerprint
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor

def require(ok,msg):
    if not ok:raise ValueError(msg)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def drilling_map(part):
    """A = extrusion start, B = end; u/v local coordinates, A physically mirrored."""
    u,n,o,t=part['u'],part['normal'],part['origin'],part['thickness'];v=cross(n,u);rows=[]
    for i,(x,y,r) in enumerate(part.get('holes',[]),1):
        rows.append(dict(id=f'H{i:02}',face='A/B',local_uv_mm=[x,y],diameter_mm=2*r,depth_mm=t,kind='through_profile',entry_xyz_mm=[o[j]+x*u[j]+y*v[j] for j in range(3)],axis_xyz=n))
    for i,b in enumerate(part.get('bores',[]),1):
        q=[x-y for x,y in zip(b['entry'],o)];z=dot(q,n);a=dot(b['axis'],n);face='other'
        if abs(z)<1e-6 and a>1-1e-7:face='A'
        elif abs(z-t)<1e-6 and a<-1+1e-7:face='B'
        rows.append(dict(id=f'F{i:02}',face=face,local_uv_mm=[dot(q,u),dot(q,v)] if face!='other' else None,diameter_mm=b['diameter'],depth_mm=b['depth'],kind='spatial_bore',entry_xyz_mm=b['entry'],axis_xyz=b['axis']))
    return rows

def tile_layout(profile,overlap=15):
    require(type(overlap) in (int,float) and math.isfinite(overlap) and 10<=overlap<=30,'sobreposição deve estar entre 10 e 30 mm')
    lo=[min(p[i] for p in profile) for i in range(2)];hi=[max(p[i] for p in profile) for i in range(2)]
    # 180 x 235 mm viewport, 5 mm breathing room around extrema
    w,h=180,235;span=[hi[i]-lo[i]+10 for i in range(2)];nx=max(1,math.ceil((span[0]-overlap)/(w-overlap)));ny=max(1,math.ceil((span[1]-overlap)/(h-overlap)))
    require(nx*ny<=100,'mais de 100 folhas por face; dividir o estudo ou usar plotter')
    return dict(lo=lo,hi=hi,columns=nx,rows=ny,viewport_mm=[w,h],step_mm=[w-overlap,h-overlap],overlap_mm=overlap)

def template_part(project,part,path,overlap=15,region=None):
    profile=part['profile']
    if region is not None:
        require(isinstance(region,list) and len(region)==4 and all(type(x) in (int,float) and math.isfinite(x) for x in region),'região de molde inválida')
        x,y,X,Y=region;require(x<X and y<Y and min(p[0] for p in profile)<=x<X<=max(p[0] for p in profile) and min(p[1] for p in profile)<=y<Y<=max(p[1] for p in profile),'região fora do perfil')
        profile=[[x,y],[X,y],[X,Y],[x,Y]]
    rows=drilling_map(part);layout=tile_layout(profile,overlap);lo,hi=layout['lo'],layout['hi'];nx,ny=layout['columns'],layout['rows'];w,h=layout['viewport_mm'];sx,sy=layout['step_mm'];faces=['B']+(['A'] if any(r['face'] in ('A','A/B') for r in rows) else [])
    c=canvas.Canvas(str(path),pagesize=A4);c.setTitle(f"Molde nominal {project['project_id']} {part['id']}")
    def txt(x,y,s,size=8):c.setFont('Helvetica',size);c.drawString(x*mm,y*mm,str(s))
    def line(x,y,X,Y):c.line(x*mm,y*mm,X*mm,Y*mm)
    for face in faces:
      for row in range(ny):
       for col in range(nx):
        c.setFillColor(HexColor('#183f3c'));txt(15,286,f"{project['project_id']} R{project['revision']:03d} | {part['id']} | FACE {face}",12);txt(15,280,f"Mosaico {row+1}/{ny} linha • {col+1}/{nx} coluna | 1:1 | NOMINAL - NÃO LIBERADO",9);txt(15,275,'Imprimir A4 a 100% (tamanho real), sem ajustar à página. Conferir os dois eixos.',8)
        if not(part.get('blank') and abs(part['thickness']-part['blank'][2])<1e-7):txt(15,270,'SEÇÃO DE EXTRUSÃO / orientação do bruto não comprovada; não é contorno de corte da chapa.',7)
        if region is not None:txt(15,267,f'RECORTE u/v {region}; trechos retos fora desta região: usar cotas da ficha.',7)
        c.setStrokeColor(HexColor('#a0a0a0'));c.setLineWidth(.4);c.rect(15*mm,30*mm,w*mm,h*mm,fill=0)
        c.saveState();clip=c.beginPath();clip.rect(15*mm,30*mm,w*mm,h*mm);c.clipPath(clip,stroke=0,fill=0)
        # coordinates on physical page: row 1 bottom; align same absolute grid crosses.
        x0=col*sx;y0=row*sy
        def xy(x,y):return (15+5+(x-lo[0] if face=='B' else hi[0]-x)-x0,30+5+y-lo[1]-y0)
        if region is not None:
            X,Y=xy(lo[0] if face=='B' else hi[0],lo[1]);clip=c.beginPath();clip.rect(X*mm,Y*mm,(hi[0]-lo[0])*mm,(hi[1]-lo[1])*mm);c.clipPath(clip,stroke=0,fill=0)
        c.setStrokeColor(HexColor('#929a96'));c.setLineWidth(.5);c.setDash()
        for gx in range(0,math.ceil((hi[0]-lo[0]+10)/10)*10+1,10):
          for gy in range(0,math.ceil((hi[1]-lo[1]+10)/10)*10+1,10):
            X=15+gx-x0;Y=30+gy-y0
            if 0<=gx-x0<=w and 0<=gy-y0<=h:
              line(X-1,Y,X+1,Y);line(X,Y-1,X,Y+1)
              if gy%50==0 and (gx%50==0 or gx-x0<overlap or gx-x0>w-overlap):txt(X+1,Y+1,f'{gx},{gy}',5)
        c.setDash();c.setStrokeColor(HexColor('#152b28'));c.setLineWidth(.75)
        for poly in [part['profile'],*part.get('cutouts',[])]:
            p=c.beginPath();X,Y=xy(*poly[0]);p.moveTo(X*mm,Y*mm)
            for point in poly[1:]:X,Y=xy(*point);p.lineTo(X*mm,Y*mm)
            p.close();c.drawPath(p)
        for r in rows:
            if r['face'] not in (face,'A/B'):continue
            X,Y=xy(*r['local_uv_mm']);rad=r['diameter_mm']/2;c.setStrokeColor(HexColor('#245b80'));c.circle(X*mm,Y*mm,rad*mm);line(X-2,Y,X+2,Y);line(X,Y-2,X,Y+2);txt(X+rad+1,Y+1,r['id'],7)
        c.restoreState();c.setStrokeColor(HexColor('#263e39'));c.setLineWidth(.7)
        # 50 mm square in separate footer (both axes); overlaps viewport? square 15x? use horizontal and vertical separate 50mm lines outside viewport in top margin impossible. horizontal 100 mm plus vertical 50 mm left gutter.
        line(15,20,115,20);line(15,18,15,22);line(115,18,115,22);txt(15,23,'Calibração horizontal: 100 mm',8)
        line(8,35,8,85);line(6,35,10,35);line(6,85,10,85);c.saveState();c.translate(5*mm,35*mm);c.rotate(90);c.setFont('Helvetica',7);c.drawString(0,0,'50 mm vertical');c.restoreState()
        txt(15,14,f"Sobreposição {overlap:g} mm. Linha 1 = inferior. Face A espelhada em u; B = vista +normal.",8)
        txt(15,9,'Contorno final sem kerf ou reserva. Cruz azul = centro; furos laterais: consultar mapa.',8)
        c.showPage()
    c.save();return dict(id=part['id'],file=Path(path).name,layout=layout,faces=faces,pages=nx*ny*len(faces),drilling=rows,region_mm=region,profile_is_cross_section=not(part.get('blank') and abs(part['thickness']-part['blank'][2])<1e-7),limitations=['perfil de extrusão nominal, não gabarito de furação tridimensional','face A espelhada; confirmar orientação na madeira','furos em faces laterais só na tabela XYZ','impressora precisa ser calibrada fisicamente']+(['recorte selecionado; não representa cobertura de todo o perfil'] if region is not None else []))

def export_print_templates(project,root,part_ids=None,overlap=15,regions=None):
    from project_cli import check
    check(project);parts={p['id']:p for p in project['parts']};ids=list(parts) if part_ids is None else part_ids
    require(isinstance(ids,list) and ids and all(isinstance(k,str) and k in parts for k in ids) and len(ids)==len(set(ids)),'IDs de molde inválidos')
    regions={} if regions is None else regions;require(isinstance(regions,dict) and set(regions)<=set(ids),'regiões devem identificar moldes selecionados')
    root=Path(root);root.mkdir(parents=True,exist_ok=True);dest=root/f"{project['project_id']}-R{project['revision']:03d}-moldes"
    if dest.exists():raise FileExistsError('moldes já exportados')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
      out=Path(tmp)/'moldes';out.mkdir();reports=[template_part(project,parts[k],out/(k+'.pdf'),overlap,regions.get(k)) for k in ids]
      r=dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),parts=reports,fabrication_released=False,files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir()})
      (out/'moldes.json').write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False));os.replace(out,dest)
    return dict(directory=str(dest),**r)
