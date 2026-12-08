"""CAD-derived filled orthographic render + optional GLB, no geometry edits."""
from pathlib import Path
import json, math, tempfile, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from connections import fingerprint
PALETTE=['#E4C69D','#86B9AC','#D6A06D','#94A9C4','#DBB1AE','#C5BE9A','#9BAE9C','#BC9EC0','#9CBECF']

def meshes(project, tolerance=.15):
    from project_cli import check
    if not isinstance(tolerance,(int,float)) or not math.isfinite(tolerance) or not .02<=tolerance<=1:raise ValueError('tolerância de malha: 0,02–1 mm')
    shapes=check(project); out=[]
    for i,(p,(s,_)) in enumerate(zip(project['parts'],shapes)):
        vs,fs=s.tessellate(tolerance,.12); v=np.array([x.toTuple() for x in vs]); f=np.asarray(fs,dtype=np.int64)
        if not len(f) or not np.isfinite(v).all() or f.min()<0 or f.max()>=len(v):raise ValueError('malha inválida')
        out.append(dict(id=p['id'],name=p['name'],vertices=v,faces=f,center=np.asarray(s.Center().toTuple()),color=PALETTE[i%len(PALETTE)]))
    return out

def export_glb(data,path):
    import trimesh
    scene=trimesh.Scene(); expected={}
    for p in data:
        # glTF metres, right-handed Y up: (x,z,-y).
        v=p['vertices'][:,[0,2,1]].copy()/1000;v[:,2]*=-1
        m=trimesh.Trimesh(vertices=v,faces=p['faces'],process=False)
        rgb=[int(p['color'][i:i+2],16) for i in (1,3,5)]
        m.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(baseColorFactor=[*rgb,255],metallicFactor=0,roughnessFactor=.8))
        scene.add_geometry(m,node_name=p['id'],geom_name=p['id']);expected[p['id']]=m.bounds
    Path(path).write_bytes(scene.export(file_type='glb'))
    loaded=trimesh.load(str(path),force='scene',process=False)
    if set(loaded.graph.nodes_geometry)!=set(expected):raise ValueError('GLB: IDs divergentes')
    for k,b in expected.items():
        mat,g=loaded.graph[k]; m=loaded.geometry[g].copy();m.apply_transform(mat)
        if not np.allclose(m.bounds,b,atol=1e-6,rtol=0):raise ValueError('GLB: limites divergentes')
    return {'nodes':len(expected),'units':'m','up':'Y','bounds_verified':True}

def render_view(data,path,camera,offsets=None,highlight=None,width=1200,height=820):
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
    offsets=offsets or {}; renderer=vtk.vtkRenderer();renderer.SetBackground(0.965,0.97,0.96)
    win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(width,height);win.SetMultiSamples(4);win.AddRenderer(renderer)
    try:
        allv=[]
        for p in data:
            v=np.ascontiguousarray(p['vertices']+np.asarray(offsets.get(p['id'],[0,0,0])),dtype=np.float64);allv.append(v)
            pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(v,deep=True)); cells=vtk.vtkCellArray(); tri=np.ascontiguousarray(np.column_stack([np.full(len(p['faces']),3),p['faces']]).ravel(),dtype=np.int64);cells.ImportLegacyFormat(numpy_to_vtkIdTypeArray(tri,deep=True));poly=vtk.vtkPolyData();poly.SetPoints(pts);poly.SetPolys(cells)
            mapper=vtk.vtkPolyDataMapper();mapper.SetInputData(poly);actor=vtk.vtkActor();actor.SetMapper(mapper);prop=actor.GetProperty();prop.SetColor(*[int(p['color'][i:i+2],16)/255 for i in (1,3,5)]);prop.SetInterpolationToFlat();prop.SetAmbient(.43);prop.SetDiffuse(.62);prop.SetSpecular(.10);prop.SetSpecularPower(18)
            if highlight and p['id'] not in highlight:prop.SetColor(.73,.75,.74);prop.SetOpacity(.24)
            renderer.AddActor(actor)
        a=np.concatenate(allv);center=(a.min(0)+a.max(0))/2; direction=np.asarray(camera,dtype=float);direction/=np.linalg.norm(direction);cam=renderer.GetActiveCamera();cam.SetFocalPoint(*center);cam.SetPosition(*(center+direction*max(1,np.linalg.norm(a.max(0)-a.min(0)))*2));cam.SetViewUp(0,0,1) if abs(direction[2])<.98 else cam.SetViewUp(0,1,0);cam.ParallelProjectionOn();renderer.ResetCamera();cam.Zoom(1.08);renderer.ResetCameraClippingRange();win.Render()
        capture=vtk.vtkWindowToImageFilter();capture.SetInput(win);capture.ReadFrontBufferOff();capture.Update();writer=vtk.vtkPNGWriter();writer.SetFileName(str(path));writer.SetInputConnection(capture.GetOutputPort());writer.Write()
        with Image.open(path) as im:
            if im.size!=(width,height) or len(im.getcolors(width*height))<2:raise ValueError('render vazio')
        return win.GetClassName()
    finally:win.Finalize()

def component_meshes(project):
    """Caixas representativas de componentes que não são madeira (lastro, pés, ferragens), em cinza escuro."""
    out=[]
    for c in project.get('components') or []:
        cx,cy,cz=c['center_mm'];w,d,h=c['box_mm'];x0,x1,y0,y1,z0,z1=cx-w/2,cx+w/2,cy-d/2,cy+d/2,cz-h/2,cz+h/2
        v=np.array([[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],dtype=float)
        f=np.array([[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]],dtype=np.int64)
        out.append(dict(id=c['id'],name=c['name'],vertices=v,faces=f,center=np.array([cx,cy,cz]),color='#5F5E5A',component=True))
    return out

def render_solid(project,root,explosion=None,highlight=None,glb=True):
    data=meshes(project)+component_meshes(project);ids={p['id'] for p in data}; explosion=explosion or {}
    if not set(explosion)<=ids or any(not isinstance(v,list) or len(v)!=3 or any(not isinstance(x,(int,float)) or not math.isfinite(x) or abs(x)>10000 for x in v) for v in explosion.values()):raise ValueError('deslocamento inválido')
    if highlight is not None and (not isinstance(highlight,list) or not set(highlight)<=ids):raise ValueError('destaque inválido')
    root=Path(root);root.mkdir(parents=True,exist_ok=True);dest=root/f"{project['project_id']}-R{project['revision']:03d}-solido"
    if dest.exists():raise FileExistsError('visualização já exportada')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        s=Path(tmp);views=[('principal',(2,-1.4,1.0),None,None),('traseira',(-1,2,1.0),None,None),('lateral',(1,0,.0),None,None)]
        if explosion:views.append(('explodido',(1,-2,1.2),explosion,None))
        if highlight:views.append(('detalhe',(1,-2,1.2),None,highlight))
        backend= None
        for name,cam,off,hi in views:backend=render_view(data,s/f'{name}.png',cam,off,hi)
        if len(data)<=16:
            cols=3; cellw=410; cellh=300; rows=(len(data)+cols-1)//cols
            sheet=Image.new('RGB',(cols*cellw,rows*cellh+72),'#f6f7f4'); draw=ImageDraw.Draw(sheet)
            font=lambda n: ImageFont.truetype('DejaVuSans.ttf',n)
            draw.text((20,18),'Componentes • '+project['project_id'],font=font(30),fill='#254346')
            for i,p in enumerate(data):
                x=(i%cols)*cellw;y=(i//cols)*cellh+72; f=s/'_piece.png'
                render_view([p],f,(1,-2,1.3),width=390,height=230)
                with Image.open(f) as im:sheet.paste(im.convert('RGB'),(x+10,y))
                draw.text((x+14,y+232),p['id']+' — '+p['name'][:27],font=font(18),fill='#254346')
                draw.rectangle((x+14,y+261,x+46,y+278),fill=p['color'])
                f.unlink()
            sheet.save(s/'componentes.png')
        legend=[{'id':p['id'],'name':p['name'],'color':p['color'],**({'component':True} if p.get('component') else {})} for p in data]
        report=dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),backend=backend,parts=len(data),triangle_count=sum(len(p['faces']) for p in data),legend=legend,explosion_mm=explosion,limitations=['cores ilustrativas, não acabamento','separação ilustrativa, não trajetória validada','sem análise estrutural','somente sólidos de madeira do projeto; ferragens externas não incluídas'])
        if glb:report['glb']=export_glb(data,s/'modelo.glb')
        (s/'visualizacao.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
        dest.mkdir()
        try:
            for f in s.iterdir():os.replace(f,dest/f.name)
        except Exception:shutil.rmtree(dest);raise
    return dict(directory=str(dest),files=sorted(x.name for x in dest.iterdir()),**report)
