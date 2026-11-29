"""0.8.2b: nominal hardware envelopes, spatial bores, explicit purchased BOM.
No thread geometry, catalog certification, torque, strength or assembly trajectory.
"""
import copy, math, json, tempfile, os, shutil, csv
from pathlib import Path
import cadquery as cq
from connections import fingerprint, planar_contacts
from physical_connections import positive
from project_cli import check  # initializes the shared CAD module path
from paineis_livres import build

def vec(v):
    if not isinstance(v,list) or len(v)!=3 or any(type(x) not in (float,int) or not math.isfinite(x) for x in v):raise ValueError('vetor XYZ inválido')
    return cq.Vector(v)
def unit(v):
    x=vec(v)
    if abs(x.Length-1)>1e-7:raise ValueError('eixo não unitário')
    return x
def cyl(o,a,d,L):return cq.Solid.makeCylinder(d/2,L,o,a)
def vol(a,b):return a.intersect(b).Volume()
def close(a,b):return abs(a-b)<=max(1e-5,abs(b)*1e-7)
def patch(a,b):
    return sum(sum(x.Area() for x in f.intersect(g).Faces()) for f in a.Faces() if f.geomType()=='PLANE' for g in b.Faces() if g.geomType()=='PLANE' and f.normalAt().dot(g.normalAt())<-.9999999 and abs((f.Center()-g.Center()).dot(f.normalAt()))<1e-6)
def bore(part,o,a,d,L,reserve=0):
    old,_=build(part)
    if reserve:
        probe=cyl(o,a,d,L+reserve)
        if not close(vol(old,probe),probe.Volume()):raise ValueError('furo cego sem reserva de madeira na ponta')
    part.setdefault('bores',[]).append(dict(entry=list(o.toTuple()),axis=list(a.toTuple()),diameter=d,depth=L))
    build(part)
def common(r,keys,ids,used):
    if set(r)!=set(keys)|{'id','type','parts'}:raise ValueError('campos de ferragem inválidos')
    id=r['id']; pair=r['parts']
    import re
    if not isinstance(id,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,39}',id) or id in ids or id in used or not isinstance(pair,list) or len(pair)!=2 or pair[0]==pair[1] or any(p not in ids for p in pair):raise ValueError('ID ou peças inválidas')
    used.add(id);return pair

def _model(project,expected_revision,hardware):
    from project_cli import check,modify_project
    check(project)
    if project['revision']!=expected_revision or project['kind']!='freeform':raise ValueError('revisão ou tipo incompatível')
    if not isinstance(hardware,list) or not 1<=len(hardware)<=50:raise ValueError('forneça 1–50 ferragens explícitas')
    p=copy.deepcopy(project);parts={x['id']:x for x in p['parts']};used=set(); envelopes=[]; records=[]
    original_contacts={tuple(c['parts']) for c in planar_contacts(project)}
    for r in hardware:
        k=r['type']; id=r['id']
        if k=='screw':
            A,B=common(r,['entry','axis','first_depth','shaft_diameter','clearance_diameter','pilot_diameter','length','head_diameter','head_height','tip_reserve'],parts,used)
            if tuple(sorted([A,B])) not in original_contacts:raise ValueError('painéis não possuem contato nominal')
            o,a=vec(r['entry']),unit(r['axis']); f,d,cd,pd,L,hd,hh,res=map(positive,[r[x] for x in ['first_depth','shaft_diameter','clearance_diameter','pilot_diameter','length','head_diameter','head_height','tip_reserve']]); b=L-f
            if not 0<pd<d<=cd<hd or b<=0:raise ValueError('dimensões de parafuso/furos incompatíveis')
            shaft=cyl(o,a,d,L);head=cyl(o-a*hh,a,hd,hh);env=shaft.fuse(head)
            # The first board must end at the specified joint; pilot must start on second entry face.
            bore(parts[A],o,a,cd,f);bore(parts[B],o+a*f,a,pd,b,res)
            # Exact simplified thread engagement: expected annulus only in second board.
            expected=math.pi*(d*d-pd*pd)/4*b
            actual=vol(build(parts[B])[0],env)
            if not close(actual,expected):raise ValueError('envolvimento nominal de rosca incompleto ou colisão da cabeça')
            intended={B:expected}; description=f'Parafuso envelope Ø{d:g} × {L:g} mm; cabeça cilíndrica Ø{hd:g} × {hh:g}; pré-furo Ø{pd:g}, profundidade {b:g} mm (hipótese, não especificação).'
        elif k=='dowel':
            A,B=common(r,['seam','axis','diameter','bore_diameter','embed_a','embed_b','extra_depth','tip_reserve'],parts,used)
            if tuple(sorted([A,B])) not in original_contacts:raise ValueError('painéis não possuem contato nominal')
            o,a=vec(r['seam']),unit(r['axis']);d,bd,ea,eb,extra,res=map(positive,[r[x] for x in ['diameter','bore_diameter','embed_a','embed_b','extra_depth','tip_reserve']]);
            if bd<d:raise ValueError('diâmetro do furo menor que cavilha nominal')
            bore(parts[A],o,-a,bd,ea+extra,res);bore(parts[B],o,a,bd,eb+extra,res);env=cyl(o-a*ea,a,d,ea+eb);intended={};description=f'Cavilha envelope Ø{d:g} × {ea+eb:g} mm; dois furos cegos Ø{bd:g}, profundidades {ea+extra:g}/{eb+extra:g} mm.'
        elif k=='bracket':
            A,B=common(r,['origin','u','v','leg_u','leg_v','width','thickness'],parts,used)
            o,u,v=vec(r['origin']),unit(r['u']),unit(r['v']); lu,lv,w,t=map(positive,[r[x] for x in ['leg_u','leg_v','width','thickness']]);
            if abs(u.dot(v))>1e-7 or min(lu,lv)<=t:raise ValueError('cantoneira inválida')
            plane=cq.Plane(origin=o,xDir=u,normal=u.cross(v));env=cq.Workplane(plane).polyline([(0,0),(lu,0),(lu,t),(t,t),(t,lv),(0,lv)]).close().extrude(w).val();intended={};description=f'Cantoneira L nominal {lu:g} × {lv:g} × {w:g}, chapa {t:g} mm, sem furos/fixadores de montagem.'
            if any(patch(env,build(parts[x])[0])<=1e-5 for x in [A,B]):raise ValueError('cantoneira não toca ambos os painéis')
        else:raise ValueError('tipo desconhecido')
        if not env.isValid() or len(env.Solids())!=1:raise ValueError('envelope inválido')
        for name,part in parts.items():
            solid=build(part)[0]
            if not close(vol(solid,env),intended.get(name,0)):raise ValueError('interferência de ferragem não prevista: '+name)
            if k=='bracket' and name not in [A,B] and patch(env,solid)>1e-5:raise ValueError('contato adicional da cantoneira')
        if any(vol(env,prev)>1e-5 for prev in envelopes):raise ValueError('ferragens sobrepostas')
        envelopes.append(env); records.append(dict(id=id,type=k,parts=[A,B],description=description,thread_engagement_mm3=intended,quantity=1,status='envelope nominal; fixação não validada'))
    result=modify_project(project,expected_revision,{'parts':p['parts']})
    # Recheck earlier hardware after later drill operations.
    for r,env in zip(records,envelopes):
        for part in result['parts']:
            if not close(vol(build(part)[0],env),r['thread_engagement_mm3'].get(part['id'],0)):raise ValueError('usinagem posterior alterou encaixe de ferragem')
    return result,records,envelopes

def model_hardware(project,expected_revision,hardware):
    result,records,_=_model(project,expected_revision,hardware)
    return dict(project=result,source_project=project,project_sha256=fingerprint(result),source_sha256=fingerprint(project),hardware=copy.deepcopy(hardware),purchased_bom=records,limitations=['geometria nominal, sem rosca ou ponta real','sobreposição intencional de rosca simplificada registrada; não é teste de resistência','cantoneira sem furos ou parafusos; comprar e conferir catálogo','furos espaciais estão em JSON, não no DXF de perfil','sem trajetória, tolerância de fabricação, torque, segurança ou ensaio físico'])

def export_hardware(model_result,root):
    from project_cli import export_project
    from render_project import projection
    import cairosvg
    source=model_result['source_project'];p,bom,envs=_model(source,source['revision'],model_result['hardware'])
    if fingerprint(p)!=model_result['project_sha256'] or p!=model_result['project'] or bom!=model_result['purchased_bom'] or fingerprint(source)!=model_result['source_sha256']:raise ValueError('modelo ou registro divergente')
    root=Path(root);root.mkdir(parents=True,exist_ok=True);dest=root/f"{p['project_id']}-R{p['revision']:03d}-ferragens"
    if dest.exists():raise FileExistsError('revisão já exportada')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage=Path(tmp); wood=export_project(p,stage); solids=[build(x)[0] for x in p['parts']]; combined=cq.Compound.makeCompound(solids+envs)
        cq.exporters.export(combined,str(stage/'montagem-com-ferragens.step')); re=cq.importers.importStep(str(stage/'montagem-com-ferragens.step')).solids().vals()
        if len(re)!=len(solids)+len(envs) or not all(x.isValid() for x in re) or not close(sum(x.Volume() for x in re),sum(x.Volume() for x in solids+envs)):raise ValueError('reimportação inválida')
        svg=projection(solids+envs,(1,-2,1.2));(stage/'montagem.svg').write_text(svg);cairosvg.svg2png(bytestring=svg.encode(),write_to=str(stage/'montagem.png'),background_color='white')
        with (stage/'ferragens.csv').open('w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f,delimiter=';');w.writerow(['ID','Tipo','Peças','Quantidade','Descrição','Situação']);w.writerows([r['id'],r['type'],' / '.join(r['parts']),r['quantity'],r['description'],r['status']] for r in bom)
        (stage/'modelo-ferragens.json').write_text(json.dumps(model_result,ensure_ascii=False,indent=2),encoding='utf8')
        # Export individual hardware envelopes separately as well.
        for r,s in zip(bom,envs):cq.exporters.export(s,str(stage/(r['id']+'.step')))
        dest.mkdir()
        try:
            for f in stage.iterdir():os.replace(f,dest/f.name)
        except Exception:shutil.rmtree(dest);raise
    return dict(directory=str(dest),wood_solids=len(solids),hardware_solids=len(envs),reimported=len(re),wood_verification=wood['verification'],files=sorted(f.name for f in dest.iterdir()),status='preliminar; sobreposição intencional registrada')
