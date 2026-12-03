"""Reusable visual consultation products from the verified CAD revision.
Images are explanatory, not a fabrication or trajectory approval. No generated
concept image is used as geometric evidence. VTK is optional at import time.
"""
from pathlib import Path
import json, math, re, tempfile, os, shutil, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from connections import fingerprint
from render_solid import meshes

BG='#f7f6f2'; INK='#263b37'; MUT='#53665f'; GREEN='#327a65'
def font(n,b=False): return ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
def label(d,xy,s,n=24,b=False,c=INK,anchor=None):d.text(xy,str(s),font=font(n,b),fill=c,anchor=anchor)
def wrap(d,xy,s,width=65,n=22,b=False,c=MUT):
    x,y=xy
    for ln in textwrap.wrap(str(s),width=width,break_long_words=True):
        label(d,(x,y),ln,n,b,c);y+=n+8
    return y

def board(title,sub,w=1600,h=1150):
    im=Image.new('RGB',(w,h),BG);d=ImageDraw.Draw(im);d.rectangle((0,0,w,9),fill=GREEN);label(d,(42,30),title,38,True);wrap(d,(42,85),sub,110,22);return im,d

def rgb(c):return tuple(int(c[i:i+2],16)/255 for i in (1,3,5))
def num(x):return f'{float(x):.4f}'.rstrip('0').rstrip('.')

def palette(project,materials=None):
    ids={p['id'] for p in project['parts']}; materials={} if materials is None else materials
    if not isinstance(materials,dict) or not set(materials)<=ids:raise ValueError('materiais: ID inválido')
    out={}
    for p in project['parts']:
        # No deduction of actual material from ID or geometry.
        m=materials.get(p['id'],{'color':'#D8B783','finish':'wood'})
        if not isinstance(m,dict) or set(m)!={'color','finish'} or not isinstance(m['color'],str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',m['color']) or m['finish'] not in ('wood','paint','plain'):raise ValueError('acabamento inválido')
        out[p['id']]=dict(m)
    return out

def offsets_for(data,offsets):
    ids={p['id'] for p in data}; offsets={} if offsets is None else offsets
    if not isinstance(offsets,dict) or not set(offsets)<=ids:raise ValueError('deslocamentos: ID inválido')
    for v in offsets.values():
        if not isinstance(v,list) or len(v)!=3 or any(not isinstance(x,(float,int)) or not math.isfinite(x) or abs(x)>10000 for x in v):raise ValueError('deslocamento inválido')
    return offsets

def render(data,path,camera=(1,-2,1.25),materials=None,offsets=None,size=(1100,780),mark=False):
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
    if not data:raise ValueError('sem peças')
    if len(data)>250:raise ValueError('máximo de 250 peças por imagem; dividir por subconjunto')
    offsets=offsets_for(data,offsets);materials=materials or {}
    camera=np.asarray(camera,dtype=float)
    if camera.shape!=(3,) or not np.isfinite(camera).all() or np.linalg.norm(camera)<1e-8:raise ValueError('câmera inválida')
    camera/=np.linalg.norm(camera)
    def poly(v,f):
        pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(np.ascontiguousarray(v,dtype=float),deep=True)); cells=vtk.vtkCellArray();cells.ImportLegacyFormat(numpy_to_vtkIdTypeArray(np.ascontiguousarray(np.column_stack([np.full(len(f),3),f]).ravel(),dtype=np.int64),deep=True));pd=vtk.vtkPolyData();pd.SetPoints(pts);pd.SetPolys(cells);return pd
    def texture():
        rng=np.random.default_rng(42);yy,xx=np.mgrid[0:512,0:512]; grain=np.sin(yy*.32+2*np.sin(xx*.017)+.7*np.sin(xx*.052+yy*.018))*.032+np.sin(yy*.85+np.sin(xx*.023))*.012+rng.normal(0,.007,(512,512));pix=(np.clip((.96+grain)[...,None]*np.ones(3),0,1)*255).astype(np.uint8);d=vtk.vtkImageData();d.SetDimensions(512,512,1);d.GetPointData().SetScalars(numpy_to_vtk(pix.reshape(-1,3),deep=True,array_type=vtk.VTK_UNSIGNED_CHAR));t=vtk.vtkTexture();t.SetInputData(d);t.InterpolateOn();t.RepeatOn();return t
    R=vtk.vtkRenderer();R.SetBackground(*rgb(BG));W=vtk.vtkRenderWindow();W.SetOffScreenRendering(1);W.SetSize(*size);W.SetMultiSamples(4);W.AddRenderer(R);R.AutomaticLightCreationOff();tx=texture();actors={};edges=[];arr=[]
    try:
        for p in data:
            k=p['id'];v=p['vertices']+np.array(offsets.get(k,[0,0,0]));arr.append(v);pd=poly(v,p['faces']);cl=vtk.vtkCleanPolyData();cl.SetInputData(pd);cl.Update();norm=vtk.vtkPolyDataNormals();norm.SetInputConnection(cl.GetOutputPort());norm.SetFeatureAngle(35);norm.SplittingOn();norm.ComputePointNormalsOn();norm.ConsistencyOn();norm.Update();m=vtk.vtkPolyDataMapper();m.SetInputConnection(norm.GetOutputPort());m.ScalarVisibilityOff();a=vtk.vtkActor();a.SetMapper(m);prop=a.GetProperty();mat=materials.get(k,{'color':p['color'],'finish':'plain'});prop.SetColor(*rgb(mat['color']));prop.SetInterpolationToPhong();prop.SetAmbient(.43);prop.SetDiffuse(.57);prop.SetSpecular(.13);prop.SetSpecularPower(24);R.AddActor(a);actors[k]=a
            if mat['finish']=='wood':
                tris=v[p['faces']];flat=tris.reshape(-1,3);nn=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]);uv=np.zeros((len(tris),3,2))
                for ax in range(3):
                    ix=np.argmax(np.abs(nn),axis=1)==ax;axes=[i for i in range(3) if i!=ax];uv[ix]=tris[ix][:,:,axes]/180
                tex=poly(flat,np.arange(len(flat)).reshape(-1,3));coords=numpy_to_vtk(uv.reshape(-1,2),deep=True);coords.SetName('UV');tex.GetPointData().SetTCoords(coords);m.SetInputData(tex);a.SetTexture(tx)
            e=vtk.vtkFeatureEdges();e.SetInputConnection(cl.GetOutputPort());e.BoundaryEdgesOn();e.FeatureEdgesOn();e.SetFeatureAngle(30);e.NonManifoldEdgesOff();e.ManifoldEdgesOff();em=vtk.vtkPolyDataMapper();em.SetInputConnection(e.GetOutputPort());em.ScalarVisibilityOff();ea=vtk.vtkActor();ea.SetMapper(em);ep=ea.GetProperty();ep.SetColor(.25,.22,.17);ep.SetOpacity(.48);ep.SetLineWidth(1.2);R.AddActor(ea);edges.append(ea)
        v=np.concatenate(arr);c=(v.min(0)+v.max(0))/2;diag=max(1,np.linalg.norm(v.max(0)-v.min(0)))
        for vec,intensity in [((-.8,-1.5,2.8),.85),((2,1,1.5),.38),((-.4,2,1),.26)]:
            l=vtk.vtkLight();l.SetLightTypeToSceneLight();l.SetPosition(*(c+np.array(vec)*diag));l.SetFocalPoint(*c);l.SetIntensity(intensity);R.AddLight(l)
        l=vtk.vtkLight();l.SetLightTypeToHeadlight();l.SetIntensity(.4);R.AddLight(l)
        cam=R.GetActiveCamera();cam.SetFocalPoint(*c);cam.SetPosition(*(c+camera*diag*2));cam.SetViewUp(0,0,1) if abs(camera[2])<.98 else cam.SetViewUp(0,1,0);cam.ParallelProjectionOn();R.ResetCamera();cam.Zoom(1.04);R.ResetCameraClippingRange();W.Render();cap=vtk.vtkWindowToImageFilter();cap.SetInput(W);cap.ReadFrontBufferOff();cap.Update();wr=vtk.vtkPNGWriter();wr.SetFileName(str(path));wr.SetInputConnection(cap.GetOutputPort());wr.Write()
        with Image.open(path) as im:
            if im.size!=size or len(im.getcolors(size[0]*size[1]))<2:raise ValueError('imagem vazia')
        anchors={}; directions={}
        if mark:
            for p in data:
                k=p['id'];origin=p['vertices'].mean(0);off=np.asarray(offsets.get(k,[0,0,0]));R.SetWorldPoint(*origin,1);R.WorldToDisplay();a=np.array(R.GetDisplayPoint()[:2]);R.SetWorldPoint(*(origin+off),1);R.WorldToDisplay();b=np.array(R.GetDisplayPoint()[:2]);q=a-b;q[1]*=-1;directions[k]=q.tolist()
            R.SetBackground(0,0,0);W.SetMultiSamples(0)
            for e in edges:e.VisibilityOff()
            codes={}
            for i,(k,a) in enumerate(actors.items(),1):
                code=(i,127,220);codes[k]=code;a.SetTexture(None);a.GetProperty().LightingOff();a.GetProperty().SetColor(*(q/255 for q in code))
            W.Render();cap.Modified();cap.Update();mask=vtk_to_numpy(cap.GetOutput().GetPointData().GetScalars()).reshape(size[1],size[0],-1)[::-1,:,:3]
            # Exact codes avoid ambiguities across adjacent IDs. No label for hidden pieces.
            for k,code in codes.items():
                yy,xx=np.where(np.all(mask==code,axis=2))
                if len(xx):
                    j=np.argmin((xx-xx.mean())**2+(yy-yy.mean())**2);anchors[k]=(int(xx[j]),int(yy[j]))
        return {'backend':W.GetClassName(),'anchors':anchors,'directions':directions,'hidden':sorted(set(actors)-set(anchors)) if mark else []}
    finally:W.Finalize()

def explode_board(project,data,offsets,dest):
    offsets=offsets_for(data,offsets)
    if not offsets or not any(any(v) for v in offsets.values()):raise ValueError('explodido exige deslocamentos explícitos')
    if len(data)>24:raise ValueError('dividir explodido em subconjuntos de até 24 peças')
    dest=Path(dest);raw=dest.with_name('_exp.png');r=render(data,raw,offsets=offsets,size=(1060,900),mark=True)
    if max(sum((x<530)==left for x,y in r['anchors'].values()) for left in (True,False))>10:raise ValueError('muitas chamadas na mesma margem; dividir subconjunto')
    im,d=board('Mapa de componentes',f"{project['project_id']} · R{project['revision']:03d} · separação ilustrativa, não trajetória",1660,1240)
    im.paste(Image.open(raw).convert('RGB'),(300,140));raw.unlink()
    for left in (True,False):
        ids=sorted([k for k,(x,y) in r['anchors'].items() if (x<530)==left],key=lambda k:r['anchors'][k][1]);ys=np.linspace(200,990,max(len(ids),1))
        for k,y in zip(ids,ys):
            x0,y0=r['anchors'][k];x0+=300;y0+=140;y=int(y);end=270 if left else 1390;elbow=290 if left else 1370
            d.line([(x0,y0),(elbow,y0),(end,y)],fill=MUT,width=2);d.ellipse((x0-4,y0-4,x0+4,y0+4),fill=GREEN);x=end-230 if left else end;d.rounded_rectangle((x,y-26,x+230,y+26),radius=9,fill='white',outline=GREEN,width=2);label(d,(x+12,y),k,min(22,max(10,int(235/max(len(k),1)))),True,anchor='lm')
            direction=np.array(r['directions'][k]);length=np.linalg.norm(direction)
            if length>1e-6 and len(k)<=12:
                u=direction/length;v=np.array([-u[1],u[0]]);mid=np.array([x+200,y]);a=mid-17*u;b=mid+17*u;d.line([tuple(a),tuple(b)],fill=GREEN,width=3);d.polygon([tuple(b),tuple(b-9*u+5*v),tuple(b-9*u-5*v)],fill=GREEN)
            # Show the actual inverse offset in the global axes, not a fictitious path.
            v=offsets.get(k,[0,0,0]);label(d,(x+12,y+32),'retorno Δ '+','.join(num(-a) for a in v),15,c=MUT)
    hidden='; '.join(r['hidden']) or 'nenhuma';wrap(d,(42,1065),'Peças não visíveis nesta câmera: '+hidden,120,20);wrap(d,(42,1120),'Setas e retorno Δ (X,Y,Z) em mm indicam deslocamento inverso ilustrativo, não trajetória de inserção. Conferir acessos e interferências.',122,20)
    im.save(dest);return {'visible':sorted(r['anchors']),'hidden':r['hidden'],'offsets_mm':offsets,'backend':r['backend']}


def part_sheets(project,part,dest):
    """Profile coordinates are complete, with separate pages for long lists.
    For longitudinal sections, extrusion length != physical sheet thickness.
    Spatial bores are recorded in global axes, not falsely drawn as profile holes.
    """
    p=part;dest=Path(dest);k=p['id'];profile=np.asarray(p['profile'],float);lo=profile.min(0);hi=profile.max(0);span=hi-lo;scale=min(650/max(span[0],1),640/max(span[1],1));ox=130;oy=860
    xy=lambda x,y:(ox+(x-lo[0])*scale,oy-(y-lo[1])*scale)
    im,d=board('Ficha '+k+' | perfil de extrusão',f"{project['project_id']} · R{project['revision']:03d} · coordenadas locais (u,v), mm · sem escala de impressão",1600,1150)
    d.polygon([xy(*q) for q in profile],fill='#c1d9cd',outline=INK,width=3)
    for cut in p.get('cutouts',[]):d.polygon([xy(*q) for q in cut],fill=BG,outline=INK,width=3)
    for x,y,r in p.get('holes',[]):
        X,Y=xy(x,y);d.ellipse((X-r*scale,Y-r*scale,X+r*scale,Y+r*scale),fill=BG,outline=INK,width=3)
    for i,(x,y) in enumerate(profile,1):
        X,Y=xy(x,y);d.ellipse((X-3,Y-3,X+3,Y+3),fill=INK)
        if len(profile)<=12:label(d,(X+7,Y-9),str(i),18,True)
    x0,y0=xy(*lo);x1,y1=xy(*hi)
    d.line((x0,900,x1,900),fill=INK,width=2);d.line((x0,889,x0,911),fill=INK,width=2);d.line((x1,889,x1,911),fill=INK,width=2);label(d,((x0+x1)/2,928),num(span[0])+' mm',24,True,anchor='mm')
    d.line((95,y0,95,y1),fill=INK,width=2);d.line((85,y0,105,y0),fill=INK,width=2);d.line((85,y1,105,y1),fill=INK,width=2);label(d,(88,(y0+y1)/2),num(span[1]),21,True,anchor='rm')
    y=wrap(d,(865,160),p['name'],42,32,True,INK)+20
    for title,value in [('Bruto informado', ' × '.join(map(num,p['blank']))+' mm' if p.get('blank') else 'não informado'),('Comprimento da extrusão',num(p['thickness'])+' mm'),('Aberturas no perfil',f"{len(p.get('cutouts',[]))} recortes; {len(p.get('holes',[]))} furos"),('Furação espacial',f"{len(p.get('bores',[]))} operações (ver tabelas)"),('Nota geométrica',(p.get('note') or 'Perfil plano extrudado')[:200])]:
        label(d,(865,y),title,22,True);y=wrap(d,(865,y+33),value,52,22)+22
    wrap(d,(42,1000),'A tabela complementar contém os vértices, recortes e furos. Extrusão pode ser longitudinal; não confundir comprimento com espessura física da chapa. Material e tolerância precisam ser confirmados.',126,20)
    f=dest/f'{k}-perfil.png';im.save(f);files=[f.name]
    rows=[f'Contorno V{i+1}: u={num(x)}; v={num(y)}' for i,(x,y) in enumerate(profile)]
    for j,c in enumerate(p.get('cutouts',[]),1):rows.extend(f'Recorte {j}, V{i+1}: u={num(x)}; v={num(y)}' for i,(x,y) in enumerate(c))
    rows.extend(f'Furo {i+1}: centro ({num(x)}, {num(y)}); Ø {num(2*r)}; passante na extrusão' for i,(x,y,r) in enumerate(p.get('holes',[])))
    for i,b in enumerate(p.get('bores',[]),1):
        rows.extend([f'Furação espacial {i}: entrada XYZ = '+', '.join(map(num,b['entry'])), '  eixo XYZ = '+', '.join(map(num,b['axis']))+f"; Ø {num(b['diameter'])}; profundidade {num(b['depth'])}"])
    rows.extend(['Origem global XYZ = '+', '.join(map(num,p['origin'])),'Eixo u = '+', '.join(map(num,p['u'])),'Normal = '+', '.join(map(num,p['normal']))])
    for page,start in enumerate(range(0,len(rows),21),1):
        im,d=board('Ficha '+k+' | coordenadas',f"{project['project_id']} · R{project['revision']:03d} · tabela {page} · dimensões nominais em mm",1600,1150)
        for i,r in enumerate(rows[start:start+21]):
            yy=155+i*43
            if i%2==0:d.rectangle((42,yy-4,1558,yy+35),fill='#e9eee8')
            label(d,(60,yy),r,22)
        wrap(d,(42,1095),'Geometria nominal; tolerâncias, acabamento e operações não são uma liberação para fabricação.',120,20)
        f=dest/f'{k}-coordenadas-{page:02d}.png';im.save(f);files.append(f.name)
    return {'id':k,'files':files,'profile_vertices':len(profile),'cutout_vertices':sum(map(len,p.get('cutouts',[]))),'holes':len(p.get('holes',[])),'bores':len(p.get('bores',[])),'extrusion_mm':p['thickness']}


def joint_section(project,shapes,joint,dest):
    """Exact CAD planar intersection, tessellated for display; crop in local section axes."""
    import cadquery as cq
    from shapely.geometry import Polygon,box
    from shapely.ops import unary_union
    ids={p['id'] for p in project['parts']};sel=joint['parts'];plane=joint['plane'];region=joint['region'];glue=joint.get('glue_pairs',[])
    if not isinstance(sel,list) or not 2<=len(sel)<=8 or len(set(sel))!=len(sel) or not set(sel)<=ids:raise ValueError('peças da seção inválidas')
    if set(plane)!={'origin','u','normal'}:raise ValueError('plano inválido')
    o,u,n=[np.asarray(plane[k],dtype=float) for k in ('origin','u','normal')]
    if any(a.shape!=(3,) or not np.isfinite(a).all() for a in (o,u,n)) or not np.isclose(np.linalg.norm(u),1) or not np.isclose(np.linalg.norm(n),1) or abs(u@n)>1e-8:raise ValueError('eixos inválidos')
    if len(region)!=4 or not np.isfinite(region).all() or region[2]<=region[0] or region[3]<=region[1]:raise ValueError('região inválida')
    v=np.cross(n,u);pl=cq.Plane(origin=tuple(o),xDir=tuple(u),normal=tuple(n));polys={}
    for p,(s,_) in zip(project['parts'],shapes):
        if p['id'] not in sel:continue
        sec=cq.Workplane(pl).newObject([s]).section().val();tri=[]
        for face in sec.Faces():
            vs,fs=face.tessellate(.03,.12);q=np.array([a.toTuple() for a in vs])-o;uv=np.column_stack((q@u,q@v))
            tri.extend(Polygon(uv[list(f)]) for f in fs if Polygon(uv[list(f)]).area>1e-9)
        geom=unary_union(tri).intersection(box(*region))
        if geom.area<1e-7:raise ValueError('seção não contém '+p['id'])
        polys[p['id']]=geom
    # Only explicitly specified interfaces can be drawn as proposed glue lines.
    lines=[];seen=set()
    for pair in glue:
        if len(pair)!=2 or len(set(pair))!=2 or not set(pair)<=set(sel) or tuple(sorted(pair)) in seen:raise ValueError('interface inválida')
        seen.add(tuple(sorted(pair)));inter=polys[pair[0]].boundary.intersection(polys[pair[1]].boundary)
        if inter.length<1e-6:raise ValueError('interface não visível na seção')
        lines.append((pair,inter))
    im,d=board('Detalhe de união | seção CAD',f"{project['project_id']} · R{project['revision']:03d} · recorte no plano informado · sem escala de impressão",1600,1130)
    scale=min(730/(region[2]-region[0]),660/(region[3]-region[1]));xy=lambda x,y:(75+(x-region[0])*scale,850-(y-region[1])*scale)
    colors=['#ddb987','#e9d7b5','#91c2af','#c3a7ca','#9cbecf','#c4c798','#d5a0a0','#b1b7c1'];summary=[]
    for i,k in enumerate(sel):
        p=polys[k];pieces=[p] if p.geom_type=='Polygon' else list(p.geoms)
        for g in pieces:
            if g.geom_type!='Polygon':continue
            d.polygon([xy(*x) for x in g.exterior.coords],fill=colors[i],outline=INK,width=2)
            for ring in g.interiors:d.polygon([xy(*x) for x in ring.coords],fill=BG,outline=INK,width=2)
        pt=p.representative_point();label(d,xy(pt.x,pt.y),k,20,True,anchor='mm');b=p.bounds;summary.append({'id':k,'bounds_uv_mm':list(b),'area_mm2_approx':p.area})
    def draw_lines(g):
        if g.geom_type=='LineString':d.line([xy(*x) for x in g.coords],fill='#16834b',width=6)
        elif hasattr(g,'geoms'):
            for a in g.geoms:draw_lines(a)
    for _,g in lines:draw_lines(g)
    y=165;label(d,(860,y),'Peças e seção local',30,True);y+=55
    for i,r in enumerate(summary):
        b=r['bounds_uv_mm'];d.rectangle((860,y,889,y+24),fill=colors[i],outline=INK);label(d,(902,y),r['id']+' — '+num(b[2]-b[0])+' × '+num(b[3]-b[1])+' mm no recorte',22);y+=44
    y+=20
    if glue:
        label(d,(860,y),'Linhas verdes: colagem proposta',25,True,GREEN);y+=42
        y=wrap(d,(860,y),'Faça montagem a seco. Aplique cola própria nas interfaces indicadas, confira alinhamento e prense conforme o fabricante. Grampos e resistência precisam ser confirmados.',55,22)+15
    else:y=wrap(d,(860,y),'Nenhuma superfície de colagem foi especificada. Definir técnica antes da montagem.',55,22)+15
    wrap(d,(42,952),'Dimensões da seção são limites do recorte, não necessariamente dimensões da peça inteira. Perfis curvos tessellados. Contato nominal não comprova adesão ou resistência.',125,21)
    wrap(d,(42,1030),'Plano global: origem '+', '.join(map(num,o))+'; u '+', '.join(map(num,u))+'; normal '+', '.join(map(num,n)),130,18)
    im.save(dest);return {'parts':summary,'plane':plane,'region':region,'glue_pairs':glue,'glue_length_mm_approx':[g.length for _,g in lines]}


def joint_detail(project,shapes,joint,dest):
    import cadquery as cq
    o,u,n=[np.asarray(joint['plane'][k],dtype=float) for k in ('origin','u','normal')];v=np.cross(n,u)
    x,y,X,Y=joint['region'];depth=joint['detail_depth']
    if not isinstance(depth,(int,float)) or not math.isfinite(depth) or not 0<depth<=1000:raise ValueError('profundidade de detalhe inválida')
    pl=cq.Plane(origin=tuple(o-n*depth/2),xDir=tuple(u),normal=tuple(n));clip=cq.Workplane(pl).center((x+X)/2,(y+Y)/2).rect(X-x,Y-y).extrude(depth).val()
    data=[];colors=['#ddb987','#e9d7b5','#91c2af','#c3a7ca','#9cbecf','#c4c798','#d5a0a0','#b1b7c1']
    for k in joint['parts']:
        idx=next(i for i,p in enumerate(project['parts']) if p['id']==k);p=project['parts'][idx];s=shapes[idx][0].intersect(clip)
        if s.Volume()<1e-7:raise ValueError('detalhe sem volume de '+k)
        vs,fs=s.tessellate(.08,.12);data.append(dict(id=k,name=p['name'],vertices=np.array([a.toTuple() for a in vs]),faces=np.array(fs),color=colors[len(data)]))
    dest=Path(dest);a=dest.with_name('_joint_a.png');b=dest.with_name('_joint_b.png');offsets=offsets_for(data,joint.get('detail_offsets'))
    if not offsets or not any(any(v) for v in offsets.values()):raise ValueError('detalhe explodido exige deslocamentos explícitos')
    ra=render(data,a,offsets=offsets,size=(730,560),mark=True);rb=render(data,b,size=(730,560),mark=True)
    im,d=board('União | detalhe tridimensional',f"{project['project_id']} · R{project['revision']:03d} · recorte de sólidos CAD · sem trajetória validada",1600,1150)
    for f,xx,title,r in [(a,42,'01  Componentes separados',ra),(b,828,'02  Posição nominal',rb)]:
        label(d,(xx,156),title,28,True);im.paste(Image.open(f).convert('RGB'),(xx,200));f.unlink()
        # ID badges placed on visible pixels. For crowded detail use legend + section.
        for k,(px,py) in r['anchors'].items():
            xx0=xx+px;yy0=200+py;d.rounded_rectangle((xx0-37,yy0-15,xx0+37,yy0+15),radius=5,fill='white',outline=INK);label(d,(xx0,yy0),k,18,True,anchor='mm')
    yy=800
    for i,p in enumerate(data):
        xx=42+(i%3)*500;Y0=yy+(i//3)*48;d.rectangle((xx,Y0,xx+25,Y0+25),fill=p['color'],outline=INK);label(d,(xx+36,Y0),p['id']+' · '+p['name'][:32],22)
    wrap(d,(42,980),'Confira a seção complementar para as superfícies de contato e a colagem proposta. As posições separadas são ilustrativas; não representam uma sequência de inserção. Prensagem, fixação e resistência dependem de verificação.',126,20)
    im.save(dest);return {'clip_depth_mm':depth,'visible_separated':sorted(ra['anchors']),'visible_assembled':sorted(rb['anchors']),'hidden_separated':ra['hidden'],'hidden_assembled':rb['hidden'],'offsets_mm':offsets}


def export_visual_guide(project,root,materials=None,explosion=None,joint=None,part_ids=None):
    from project_cli import check
    shapes=check(project);data=meshes(project);ids={p['id'] for p in data}; mats=palette(project,materials)
    selected=sorted(ids) if part_ids is None else part_ids
    if not isinstance(selected,list) or len(set(selected))!=len(selected) or not set(selected)<=ids:raise ValueError('fichas: IDs inválidos')
    root=Path(root);root.mkdir(parents=True,exist_ok=True);dest=root/f"{project['project_id']}-R{project['revision']:03d}-guia-visual"
    if dest.exists():raise FileExistsError('guia já exportado')
    with tempfile.TemporaryDirectory(dir=root) as t:
        s=Path(t);raw=s/'_render.png';report=dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),materials=mats,parts=len(data),status='consulta_preliminar',limitations=['acabamento simulado, não especificação','não valida trajetória, fixação ou resistência','cotas nominais; não libera fabricação','ferragens externas não incluídas'])
        for name,cam in [('principal',(1,-2,1.25)),('posterior',(-1,2,1.1))]:
            r=render(data,raw,cam,materials=mats,size=(1516,900));im,d=board('Estudo de acabamento | '+name,f"{project['project_id']} · R{project['revision']:03d} · mesmos sólidos CAD · acabamento ilustrativo",1600,1150);im.paste(Image.open(raw).convert('RGB'),(42,145));wrap(d,(42,1080),'Cores e textura são propostas visuais; não correspondem à especificação de madeira ou pintura.',130,20);im.save(s/f'{name}.png');report['backend']=r['backend']
        raw.unlink()
        if explosion is not None:report['explosion']=explode_board(project,data,explosion,s/'explodido-identificado.png')
        if joint is not None:
            report['section']=joint_section(project,shapes,joint,s/'secao-uniao.png')
            if 'detail_depth' in joint:report['joint_detail']=joint_detail(project,shapes,joint,s/'detalhe-uniao.png')
        report['sheets']=[part_sheets(project,p,s) for p in project['parts'] if p['id'] in selected]
        (s/'guia-visual.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False))
        dest.mkdir()
        try:
            for f in s.iterdir():os.replace(f,dest/f.name)
        except Exception:shutil.rmtree(dest);raise
    return dict(directory=str(dest),files=sorted(p.name for p in dest.iterdir()),**report)
