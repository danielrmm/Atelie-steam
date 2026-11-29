"""Perfis planos extrudados com furos passantes; unidades mm. Requer cadquery, shapely, ezdxf."""
import math, json, csv, sys, itertools
from pathlib import Path
import cadquery as cq
import ezdxf
from shapely.geometry import Polygon, Point
from shapely.validation import explain_validity

def area(poly): return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1])))/2

def panel(id,name,profile,thickness,origin=(0,0,0),u=(1,0,0),normal=(0,0,1),holes=(),cutouts=(),note='',blank=None):
    return dict(id=id,name=name,profile=profile,thickness=thickness,origin=origin,u=u,normal=normal,holes=list(holes),cutouts=list(cutouts),note=note,blank=blank)

def build(p):
    t=p['thickness']; v=p['profile']; poly=Polygon(v)
    if not math.isfinite(t) or t<=0 or not poly.is_valid or poly.area<=1e-6: raise ValueError(f"{p['id']}: perfil/espessura inválido")
    u,n=map(cq.Vector,[p['u'],p['normal']]); o=cq.Vector(p['origin'])
    if abs(u.Length-1)>1e-7 or abs(n.Length-1)>1e-7 or abs(u.dot(n))>1e-7: raise ValueError('eixos devem ser unitários e ortogonais')
    plane=cq.Plane(origin=o,xDir=u,normal=n)
    solid=cq.Workplane(plane).polyline(v).close().extrude(t).val(); used=[]; a=area(v)
    for h in p.get('holes',[]):
        x,y,r=h
        if r<=0: raise ValueError('raio inválido')
        disk=Point(x,y).buffer(r,quad_segs=128)
        if not poly.contains(Point(x,y)) or poly.boundary.distance(Point(x,y))<=r+1e-6: raise ValueError('furo fora do perfil ou tangente')
        if any(disk.intersects(q) for q in used): raise ValueError('recortes sobrepostos')
        used.append(disk); a-=math.pi*r*r
        solid=solid.cut(cq.Workplane(plane).center(x,y).circle(r).extrude(t).val())
    for v2 in p.get('cutouts',[]):
        hole=Polygon(v2)
        if not hole.is_valid or not poly.contains(hole) or poly.boundary.distance(hole)<=1e-6 or any(hole.intersects(q) for q in used): raise ValueError('recorte inválido/sobreposto')
        used.append(hole); a-=area(v2)
        solid=solid.cut(cq.Workplane(plane).polyline(v2).close().extrude(t).val())
    if not solid.isValid() or len(solid.Solids())!=1 or abs(solid.Volume()-a*t)>max(1e-5,a*t*1e-8): raise ValueError('sólido ou volume inválido')
    # World-space straight bores; full cylindrical volume must be in remaining wood.
    for bore in p.get('bores',[]):
        entry,axis=map(cq.Vector,[bore['entry'],bore['axis']]); r=bore['diameter']/2; depth=bore['depth']
        if abs(axis.Length-1)>1e-7 or not all(math.isfinite(x) for x in (*entry.toTuple(),*axis.toTuple(),r,depth)) or min(r,depth)<=0:raise ValueError('furação cilíndrica inválida')
        # Entry must lie on a planar exterior face normal to the drill axis.
        point=cq.Vertex.makeVertex(*entry.toTuple())
        if not any(f.geomType()=='PLANE' and f.normalAt().dot(axis)<-.9999999 and f.distance(point)<1e-6 for f in solid.Faces()):raise ValueError('entrada de furação não está em face plana perpendicular')
        tool=cq.Solid.makeCylinder(r,depth,entry,axis)
        expected=math.pi*r*r*depth; removed=solid.intersect(tool).Volume()
        if abs(removed-expected)>max(1e-6,expected*1e-7):raise ValueError('furação sai da madeira ou cruza recorte existente')
        before=solid.Volume(); solid=solid.cut(tool)
        if not solid.isValid() or len(solid.Solids())!=1 or abs(before-solid.Volume()-expected)>max(1e-6,expected*1e-7):raise ValueError('usinagem inválida')
    return solid,solid.Volume()/t

def house(w=450,d=400,e=320,t=15,r=100,o=20,door=180):
    if not all(math.isfinite(v) for v in (w,d,e,t,r,o,door)) or min(w,d,e,t,r,door)<=0 or o<0 or w<=4*t or d<=2*t or e<=t+door+20 or door>=w-4*t: raise ValueError('dimensões incompatíveis com piloto')
    s=2*r/w; q=t*math.sqrt(1+s*s); x=w/2; z=e+r
    g=[(0,t),(w,t),(w,e),(x,z),(0,e)]
    roof1=[(-o,e-s*o),(x,z),(x,z+q),(-o,e-s*o+q)]
    roof2=[(x,z),(w+o,e-s*o),(w+o,e-s*o+q),(x,z+q)]
    # Faces XZ, normal -Y; perfil longitudinal dos painéis chanfrados.
    u=(1,0,0); n=(0,-1,0); front=(0,t,0); rear=(0,d,0); side=(0,d-t,0); roof=(0,d+o,0)
    L=math.hypot(x+o,r+s*o); blankw=L+t*s
    return [panel('P01','Piso',[(0,0),(w,0),(w,d),(0,d)],t,blank=[w,d,t]),
        panel('P02','Frente',g,t,front,u,n,holes=[(x,t+door/2+20,door/2)],blank=[w,z-t,t]),
        panel('P03','Traseira',g,t,rear,u,n,blank=[w,z-t,t]),
        panel('P04','Lateral esquerda',[(0,t),(t,t),(t,e+s*t),(0,e)],d-2*t,side,u,n,note='Seção transversal; borda superior chanfrada',blank=[d-2*t,e+s*t-t,t]),
        panel('P05','Lateral direita',[(w-t,t),(w,t),(w,e),(w-t,e+s*t)],d-2*t,side,u,n,note='Seção transversal; borda superior chanfrada',blank=[d-2*t,e+s*t-t,t]),
        panel('P06','Telhado esquerdo',roof1,d+2*o,roof,u,n,note='Seção transversal; cortes verticais de cumeeira e beiral',blank=[d+2*o,blankw,t]),
        panel('P07','Telhado direito',roof2,d+2*o,roof,u,n,note='Seção transversal; cortes verticais de cumeeira e beiral',blank=[d+2*o,blankw,t])]

def validate(parts):
    ids=[p['id'] for p in parts]
    if len(set(ids))!=len(ids): raise ValueError('IDs duplicados')
    shapes=[build(p) for p in parts]; hits=[]
    for (p,(a,_)),(q,(b,_)) in itertools.combinations(zip(parts,shapes),2):
        vol=sum(s.Volume() for s in a.intersect(b).Solids())
        if vol>1e-5: hits.append([p['id'],q['id'],vol])
    if hits: raise ValueError(f'Interferências: {hits}')
    return shapes

def export(parts,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True); shapes=validate(parts)
    compound=cq.Compound.makeCompound([s for s,a in shapes]); cq.exporters.export(compound,str(out/'montagem.step'))
    loaded=cq.importers.importStep(str(out/'montagem.step')).solids().vals()
    assert len(loaded)==len(parts) and all(s.isValid() for s in loaded)
    vol=sum(s.Volume() for s,a in shapes); err=abs(sum(s.Volume() for s in loaded)-vol); assert err<max(1e-5,vol*1e-8)
    with (out/'pecas.csv').open('w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f,delimiter=';');wr.writerow(['ID','Peça','Bruto A mm','Bruto B mm','Espessura madeira mm','Volume líquido mm³','Observação'])
        for p,(shape,a) in zip(parts,shapes):
            wr.writerow([p['id'],p['name'],*[round(v,3) if v is not None else '' for v in (p.get('blank') or [None,None,None])],round(shape.Volume(),3),p.get('note','')+(' | Furos espaciais: consultar furacoes.json; DXF não os representa.' if p.get('bores') else '')])
            doc=ezdxf.new();doc.units=4; m=doc.modelspace(); m.add_lwpolyline(p['profile'],close=True)
            for x,y,r in p.get('holes',[]):m.add_circle((x,y),r)
            for h in p.get('cutouts',[]):m.add_lwpolyline(h,close=True)
            path=out/f"{p['id']}-perfil-extrusao.dxf"; doc.saveas(path); assert not ezdxf.readfile(path).audit().errors
    if any(p.get('bores') for p in parts):
        (out/'furacoes.json').write_text(json.dumps({p['id']:p['bores'] for p in parts if p.get('bores')},ensure_ascii=False,indent=2))
    (out/'projeto.json').write_text(json.dumps({'units':'mm','parts':parts},ensure_ascii=False,indent=2))
    bb=compound.BoundingBox(); result=dict(parts=len(parts),reimported=len(loaded),interferences=0,volume_mm3=vol,step_volume_error_mm3=err,bounds_mm=[bb.xlen,bb.ylen,bb.zlen],dxf_audit=len(parts),notes='DXF = perfil de extrusão local, NÃO plano de corte de todas as chapas. Brutos estimados; não inclui tolerâncias ou juntas.')
    (out/'verificacao.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)); return result

if __name__=='__main__':
    src,out=sys.argv[1:3]; data=json.loads(Path(src).read_text())
    print(export(data['parts'] if 'parts' in data else house(**data),out))
