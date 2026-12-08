"""0.9.1c — explicit static screening, never a structural certification.
Units: mm, N, MPa, kg/m³. Geometry is rechecked on each call.
"""
import math
from project_brief import require, txt, positive, digest, validate_brief, readiness
G=9.80665

def number(x): return type(x) in (int,float) and math.isfinite(x)
def vector(x,n): return isinstance(x,list) and len(x)==n and all(number(v) for v in x)
def identity(p): return dict(project_id=p['project_id'],revision=p['revision'],project_sha256=digest(p))
def geometry(project):
    from project_cli import check
    return {p['id']:s for p,(s,_) in zip(project['parts'],check(project))}

def mass_data(project,densities,shapes):
    require(isinstance(densities,dict) and set(densities)==set(shapes),'densidade de todas as peças necessária')
    rows=[]
    for pid,s in shapes.items():
        d=densities[pid]; require(isinstance(d,dict) and set(d)=={'kg_m3','basis','status'} and positive(d['kg_m3']) and txt(d['basis']) and d['status'] in ('measured','documented','assumption'),'densidade inválida: '+pid)
        m=s.Volume()*1e-9*d['kg_m3']; c=list(s.Center().toTuple())
        rows.append(dict(part=pid,mass_kg=m,volume_mm3=s.Volume(),center_mm=c,density=d))
    wood=sum(x['mass_kg'] for x in rows)
    comps=[dict(component=c['id'],name=c['name'],kind=c['kind'],mass_kg=c['mass_kg'],center_mm=list(c['center_mm']),status=c['status'],basis=c['basis']) for c in project.get('components') or []]
    allm=rows+comps;total=sum(x['mass_kg'] for x in allm); require(positive(total),'massa inválida')
    return dict(**identity(project),mass_kg=total,wood_mass_kg=wood,components_mass_kg=total-wood,center_mm=[sum(x['mass_kg']*x['center_mm'][j] for x in allm)/total for j in range(3)],parts=rows,components=comps,assumed_density_parts=[x['part'] for x in rows if x['density']['status']=='assumption'],limitations=['Sólidos de madeira do CAD mais componentes declarados (lastro, pés, ferragens) com massa informada; acabamento, ocupantes e conteúdo não incluídos. Acrescentar como cargas explícitas ou registrar omissão.'])

def estimate_mass(project,densities): return mass_data(project,densities,geometry(project))

def contact_support(shapes,supports):
    from shapely.geometry import MultiPoint
    require(isinstance(supports,list) and supports and len(set(supports))==len(supports) and all(x in shapes for x in supports),'IDs de apoio inválidos')
    z=min(s.BoundingBox().zmin for s in shapes.values()); points=[]; actual=[]; line=[]
    for pid,s in shapes.items():
        found=[]
        for f in s.Faces():
            if f.geomType()=='PLANE' and f.normalAt().z<-.999999 and abs(f.Center().z-z)<1e-6 and f.Area()>1e-5:
                vs=[v.Center().toTuple() for v in f.Vertices()]; found.extend((v[0],v[1]) for v in vs)
        if not found:
            # Contato em linha ou ponto (roda poligonal, perna inclinada, quina): vértices no plano de apoio.
            low=[v.Center().toTuple() for v in s.Vertices() if abs(v.Center().z-z)<0.05]
            if low: line.append(pid);found=[(v[0],v[1]) for v in low]
        if found: actual.append(pid);points.extend(found)
    require(set(actual)==set(supports),'apoios declarados diferem das peças que tocam o chão no CAD (faces, arestas ou vértices no plano mais baixo); chão rígido e plano apenas')
    hull=MultiPoint(points).convex_hull; require(hull.geom_type=='Polygon' and hull.area>1e-5,'polígono de apoio degenerado')
    from shapely.geometry.polygon import orient
    return z,list(orient(hull,sign=1).exterior.coords)[:-1],line

def critical_forces(mass,hull,z,top_z,points=None):
    """Força horizontal, na vertical do centro de massa, que leva o centro de pressão à borda do apoio, em +X, −X,
    +Y e −Y, para cada ponto de aplicação (padrão: o topo). Use pontos realistas do objeto: alça, encosto,
    guidão, borda onde a criança puxa. Corpo rígido sem deslizamento; indicador comparativo, não resistência."""
    from shapely.geometry import Polygon,LineString,Point
    poly=Polygon(hull);x,y,_=mass['center_mm'];W=mass['mass_kg']*G;rows=[]
    inside=poly.contains(Point(x,y))
    pts_app=points or [dict(label='topo',height_mm=top_z-z,basis='ponto mais alto do modelo')]
    for app in pts_app:
        h=app['height_mm']
        for name,(dx,dy) in (('+X',(1,0)),('-X',(-1,0)),('+Y',(0,1)),('-Y',(0,-1))):
            far=LineString([(x,y),(x+dx*1e6,y+dy*1e6)]).intersection(poly.exterior)
            pts=[far] if far.geom_type=='Point' else list(getattr(far,'geoms',[]))
            d=min((Point(x,y).distance(q) for q in pts),default=0.) if inside else 0.
            f=W*d/h if h>0 else 0.
            rows.append(dict(direction=name,point=app['label'],distance_to_edge_mm=d,application_height_mm=h,force_N=f,force_kgf=f/G))
    return rows

def stability_data(project,mass,shapes,supports,load_cases,support_basis,min_margin_mm,friction=None,force_points=None):
    import cadquery as cq
    require(txt(support_basis) and number(min_margin_mm) and min_margin_mm>=0,'justificar apoio e margem solicitada')
    require(friction is None or (isinstance(friction,dict) and set(friction)=={'mu','basis'} and positive(friction['mu']) and friction['mu']<=1.5 and txt(friction['basis'])),'atrito: {mu, basis} com 0 < mu <= 1,5')
    require(force_points is None or (isinstance(force_points,list) and 0<len(force_points)<=6 and all(isinstance(q,dict) and set(q)=={'label','height_mm','basis'} and txt(q['label']) and positive(q['height_mm']) and txt(q['basis']) for q in force_points)),'pontos de aplicação: [{label, height_mm acima do apoio, basis}]')
    z,hull,line_contacts=contact_support(shapes,supports)
    require(isinstance(load_cases,list) and 1<=len(load_cases)<=50,'fornecer casos explícitos, inclusive peso próprio')
    seen=set();rows=[]
    for case in load_cases:
        require(isinstance(case,dict) and set(case)=={'id','basis','kind','forces'} and txt(case['id']) and case['id'] not in seen and txt(case['basis']) and case['kind'] in ('self_weight','intended_use','foreseeable_misuse','other') and isinstance(case['forces'],list),'caso inválido');seen.add(case['id'])
        require(case['kind']!='self_weight' or not case['forces'],'peso próprio não contém forças externas');require(case['kind']=='self_weight' or case['forces'],'caso externo exige forças')
        x,y,cz=mass['center_mm'];weight=mass['mass_kg']*G
        fx=fy=0.;fz=-weight;mx=-y*weight;my=x*weight;has_horizontal=False
        for f in case['forces']:
            require(isinstance(f,dict) and set(f)=={'part','point_mm','force_N','basis'} and f['part'] in shapes and vector(f['point_mm'],3) and vector(f['force_N'],3) and txt(f['basis']),'força inválida')
            px,py,pz=f['point_mm'];a,b,c=f['force_N'];require(c<=0 and abs(a)+abs(b)+abs(c)>0,'somente força horizontal e/ou descendente não nula; tração vertical fora do escopo')
            require(shapes[f['part']].distance(cq.Vertex.makeVertex(px,py,pz))<1e-5,'ponto de aplicação não pertence ao sólido indicado')
            has_horizontal=has_horizontal or abs(a)+abs(b)>1e-9
            fx+=a;fy+=b;fz+=c;mx+=py*c-(pz-z)*b;my+=(pz-z)*a-px*c
        cop=[my/(-fz),-mx/(-fz)]; margins=[]
        for i,(ax,ay) in enumerate(hull):
            bx,by=hull[(i+1)%len(hull)];dx,dy=bx-ax,by-ay
            d=(dx*(cop[1]-ay)-dy*(cop[0]-ax))/math.hypot(dx,dy)
            margins.append(dict(edge=[list(hull[i]),list(hull[(i+1)%len(hull)])],margin_mm=d,net_moment_Nmm=d*(-fz)))
        margin=min(v['margin_mm'] for v in margins)
        horizontal=math.hypot(fx,fy);slides=None if friction is None or not has_horizontal else horizontal>friction['mu']*(-fz)
        rows.append(dict(id=case['id'],kind=case['kind'],basis=case['basis'],resultant_N=[fx,fy,fz],center_of_pressure_mm=cop,min_margin_mm=margin,edge_moments=margins,within_requested_margin=margin>1e-7 and margin>=min_margin_mm,sliding_not_checked=has_horizontal and friction is None,slides=slides))
    top=max(sh.BoundingBox().zmax for sh in shapes.values());crit=critical_forces(mass,hull,z,top,force_points);W=mass['mass_kg']*G;cg_h=mass['center_mm'][2]-z
    from steam_trail import _circle_diameter
    round_contacts=[pid for pid in line_contacts if _circle_diameter(next(q for q in project['parts'] if q['id']==pid)['profile'])]
    wheels=[c['id'] for c in project.get('components') or [] if c['kind']=='wheel']+round_contacts
    # Peça redonda apoiada rola no próprio plano: a força nesse sentido empurra o objeto antes de tombá-lo (sem freio).
    roll_axes={('X' if abs(q['normal'][1])>.9 else 'Y') for q in project['parts'] if q['id'] in round_contacts and abs(q['normal'][2])<.1 and max(abs(q['normal'][0]),abs(q['normal'][1]))>.9}
    for r in crit: r['rolls_before_tipping']=r['direction'][1] in roll_axes
    slide=None if friction is None else dict(mu=friction['mu'],basis=friction['basis'],force_N=friction['mu']*W,force_kgf=friction['mu']*W/G,first_event={r['direction']+' / '+r['point']:('escorrega' if friction['mu']*W<r['force_N'] else 'tomba') for r in crit},applies_only_without_rolling=bool(wheels))
    return dict(**identity(project),support_plane_z_mm=z,support_parts=supports,support_polygon_mm=[list(v) for v in hull],support_basis=support_basis,requested_margin_mm=min_margin_mm,cases=rows,all_cases_within_margin=all(x['within_requested_margin'] for x in rows),critical_forces=crit,weakest_direction=min([r for r in crit if not r['rolls_before_tipping']] or crit,key=lambda r:r['force_N'])['direction'],weakest_point=min([r for r in crit if not r['rolls_before_tipping']] or crit,key=lambda r:r['force_N'])['point'],rolling_axes=sorted(roll_axes),wheels=wheels,line_contact_supports=line_contacts,center_of_mass_height_mm=cg_h,potential_energy_J=W*cg_h/1000,sliding=slide,limitations=['Rodas (componentes wheel ou peças redondas apoiadas no chão): o objeto rola; o atrito de escorregamento só vale no sentido travado ou com freio, e rampas exigem análise própria.' if wheels else 'Sem rodas declaradas.','Forças críticas: força horizontal no ponto de aplicação indicado (padrão: topo), na vertical do centro de massa, sem deslizamento; comparam conceitos e sentidos, não são capacidade nem limite seguro. Energia potencial do centro de massa indica consequência de queda; não é energia de impacto.','Corpo rígido monolítico sobre plano horizontal, apoios não ancorados; não calcula escorregamento, deformação, atrito, resistência das juntas, impactos, ancoragem ou arrancamento. Polígono derivado dos vértices de faces de apoio; bordas curvas aproximadas conservadoramente.'] + (['Apoio em linha ou ponto ('+', '.join(line_contacts)+'): contato concentrado; verificar marca no piso, afundamento e desgaste.'] if line_contacts else []))

def screen_stability(project,densities,supports,load_cases,support_basis,min_margin_mm,friction=None,force_points=None):
    shapes=geometry(project);return stability_data(project,mass_data(project,densities,shapes),shapes,supports,load_cases,support_basis,min_margin_mm,friction,force_points)

def path_data(project,shapes,supports,transfers):
    """Only descending compression at horizontal planar contact; not a joint calculation."""
    from connections import planar_contacts
    contacts={tuple(x['parts']) for x in planar_contacts(project)}; require(isinstance(transfers,list),'transferências explícitas necessárias'); edges={k:[] for k in shapes};rows=[]
    for t in transfers:
        require(isinstance(t,dict) and set(t)=={'from','to','basis'} and t['from'] in shapes and t['to'] in shapes and t['from']!=t['to'] and txt(t['basis']),'transferência inválida')
        a,b=t['from'],t['to'];require(tuple(sorted((a,b))) in contacts and b not in edges[a],'contato ausente/repetido')
        ar=0.
        for f in shapes[a].Faces():
            if f.geomType()!='PLANE' or f.normalAt().z>-.999999:continue
            for g in shapes[b].Faces():
                if g.geomType()!='PLANE' or g.normalAt().z<.999999 or abs(f.Center().z-g.Center().z)>1e-6:continue
                ar+=sum(q.Area() for q in f.intersect(g).Faces())
        require(ar>1e-5,'transferência não possui interface horizontal de compressão')
        require(shapes[a].Center().z>shapes[b].Center().z+1e-6,'transferência descendente não demonstrada')
        edges[a].append(b);rows.append(dict(**t,area_mm2=ar))
    from functools import lru_cache
    @lru_cache(None)
    def reaches(k):return k in supports or any(reaches(b) for b in edges[k])
    missing=[k for k in shapes if not reaches(k)]
    return dict(**identity(project),transfers=rows,parts_without_path=missing,all_parts_reach_support=not missing,limitations=['Grafo de contatos horizontais em compressão descendente; não resolve tração, cisalhamento, engastamento, rigidez, repartição de forças ou capacidade. Travamento lateral requer verificação independente.'])

def beam_screen(project,part,span_axis,modulus_MPa,allowable_MPa,deflection_limit_mm,center_load_N,uniform_load_N,material_basis,support_basis,load_basis,density):
    """Euler-Bernoulli rectangular prismatic member, ideal simple supports at ends."""
    shapes=geometry(project);require(part in shapes and span_axis in ('x','y'),'peça/eixo horizontal inválido');p=next(p for p in project['parts'] if p['id']==part);s=shapes[part];b=s.BoundingBox()
    require(not any(p.get(k) for k in ('holes','cutouts','bores')) and abs(s.Volume()-b.xlen*b.ylen*b.zlen)<=max(1e-5,s.Volume()*1e-8),'somente prisma retangular alinhado sem recortes/furos')
    require(all(positive(v) for v in (modulus_MPa,allowable_MPa,deflection_limit_mm)) and all(number(v) and v>=0 for v in (center_load_N,uniform_load_N)) and all(txt(v) for v in (material_basis,support_basis,load_basis)),'parâmetros/justificativas inválidos')
    dm=mass_data(dict(project,parts=[p]),{part:density},{part:s})['mass_kg'];L=b.xlen if span_axis=='x' else b.ylen;B=b.ylen if span_axis=='x' else b.xlen;H=b.zlen
    require(L/H>=10,'viga curta fora do escopo Euler-Bernoulli; avaliar cisalhamento')
    I=B*H**3/12;S=I/(H/2);W=uniform_load_N+dm*G;M=center_load_N*L/4+W*L/8;stress=M/S;delta=center_load_N*L**3/(48*modulus_MPa*I)+5*W*L**3/(384*modulus_MPa*I)
    return dict(**identity(project),part=part,span_mm=L,section_mm=[B,H],I_mm4=I,section_modulus_mm3=S,weight_N=dm*G,center_load_N=center_load_N,uniform_total_N=W,stress_MPa=stress,deflection_mm=delta,allowable_MPa=allowable_MPa,deflection_limit_mm=deflection_limit_mm,within_limits=stress<=allowable_MPa and delta<=deflection_limit_mm,material_basis=material_basis,support_basis=support_basis,load_basis=load_basis,density=density,limitations=['Modelo ideal simplesmente apoiado nas extremidades, carga central e distribuída uniforme, peso próprio incluído; condições de apoio não verificadas. E e tensão admissível informados, não inferidos. Sem cisalhamento, flambagem, fluência, concentração de tensões, ligações ou validação de painéis como placa.'])

def review_use_cases(brief,cases=None):
    profile=brief['fields'].get('use_profile',{}).get('value')
    mobile=isinstance(profile,dict) and profile.get('mode') in ('foot_propelled','pushed','ride_on')
    required={'forward_wheel_stop','turn_lateral','edge_support','front_collision','rear_pull'} if mobile else set()
    cases=[] if cases is None else cases;require(isinstance(cases,list),'casos de uso devem ser uma lista')
    seen=set();rows=[]
    for case in cases:
        require(isinstance(case,dict) and set(case)=={'id','method','status','basis','verification'} and all(txt(case[k]) for k in ('id','method','basis','verification')) and case['status'] in ('pending','planned','external_evidence') and case['id'] not in seen,'caso de uso inválido')
        seen.add(case['id']);rows.append(case)
    pending=[identifier+': planejar e verificar cenário do modo móvel' for identifier in sorted(required-seen)]
    pending += [x['id']+': '+x['verification'] for x in rows if x['id'] in required and x['status']!='external_evidence']
    if mobile:pending.append('modo móvel: triagem estática não verifica impacto, travamento de roda, curva, torção ou resistência das ligações; avaliação específica pendente')
    return dict(required=sorted(required),cases=rows,pending=pending,all_required_recorded=required<=seen,physical_verification='pending',limitations=['Registro de método/evidência externa não é execução ou validação dinâmica pelo motor.'])

def review_technical(brief,project,densities,supports,load_cases,support_basis,min_margin_mm,transfers,beam_checks,risks,playground_benchmark=False,applicability_basis='',construction=None,use_cases=None,friction=None,force_points=None):
    """One auditable report; retain M2/M3. M4–M6 are not earned by analytical screening."""
    from project_cli import verify_project
    from safety_geometry import review_safety_geometry
    v=verify_project(project);m=readiness(brief,project,v);require(m['maturity']=='M2','brief/envelope/geometry not verified');shapes=geometry(project)
    mass=mass_data(project,densities,shapes);st=stability_data(project,mass,shapes,supports,load_cases,support_basis,min_margin_mm,friction,force_points);path=path_data(project,shapes,supports,transfers)
    require(isinstance(beam_checks,list),'lista de flexão explícita');beams=[]
    for q in beam_checks:
        require(isinstance(q,dict) and 'part' in q and q['part'] in densities and 'density' not in q,'flexão deve usar densidade do projeto');beams.append(beam_screen(project,density=densities[q['part']],**q))
    safety=review_safety_geometry(brief,project,risks,playground_benchmark,applicability_basis);blocks=list(safety['pending']);u=brief['fields']['use']['value'];kinds={c['kind'] for c in load_cases}
    if 'self_weight' not in kinds:blocks.append('incluir caso peso próprio')
    if (u['human_load'] or m['maturity']=='M2' and brief['class_choice']['value'] in ('B','C')) and 'intended_use' not in kinds:blocks.append('definir caso de carga de uso')
    if u['child_use'] and 'foreseeable_misuse' not in kinds:blocks.append('definir casos de mau uso previsível com base no objeto')
    if mass['assumed_density_parts']:blocks.append('densidades hipotéticas: confirmar antes de conclusão técnica')
    if not st['all_cases_within_margin']:blocks.append('margem de estabilidade insuficiente em pelo menos um caso; redesenhar')
    if any(c['sliding_not_checked'] for c in st['cases']):blocks.append('força horizontal: verificar escorregamento, travamento e ligações separadamente')
    slid=[c['id'] for c in st['cases'] if c.get('slides')]
    if slid:blocks.append('escorrega antes de tombar nos casos: '+', '.join(slid)+'; usar pés antiderrapantes ou rever o apoio')
    if u['anchored']:blocks.append('apoio ancorado: cálculo de corpo livre não verifica ancoragem')
    if not path['all_parts_reach_support']:blocks.append('caminho de compressão não demonstrado para: '+', '.join(path['parts_without_path']))
    if any(not x['within_limits'] for x in beams):blocks.append('flexão acima do critério informado; redesenhar')
    if u['human_load'] or brief['class_choice']['value']=='C':blocks.append('carga humana: avaliação específica de resistência, ligações, rigidez e ensaio indispensável')
    use_coverage=review_use_cases(brief,use_cases);blocks+=use_coverage['pending']
    report=None
    if construction is not None:
        from construction_design import review_construction
        require(isinstance(construction,dict) and not {'project','brief'}&set(construction),'especificação construtiva inválida')
        report=review_construction(brief,project,**construction);m['maturity']=report['maturity']
        if not report['specification_complete']:blocks.append('especificação construtiva incompleta')
    else:blocks.append('revalidar especificação construtiva (M3)')
    return dict(**identity(project),brief_sha256=digest(brief),inputs_sha256=digest(dict(densities=densities,supports=supports,load_cases=load_cases,support_basis=support_basis,min_margin_mm=min_margin_mm,transfers=transfers,beam_checks=beam_checks,risks=risks,playground_benchmark=playground_benchmark,applicability_basis=applicability_basis,construction=construction,use_cases=use_cases,**({} if friction is None else dict(friction=friction)),**({} if force_points is None else dict(force_points=force_points)))),maturity=m,mass=mass,stability=st,load_paths=path,beams=beams,safety=safety,use_case_coverage=use_coverage,construction=report,blockers=list(dict.fromkeys(blocks)),screening_without_listed_blockers=not blocks,technical_verification_complete=False,fabrication_released=False,limitations=['Triagem analítica parcial; ausência de bloqueios listados não demonstra segurança. Não promove M4/M5/M6. Verificar casos, propriedades, apoios, ligações, travamento, tolerâncias, uso e inspeção física.'])
