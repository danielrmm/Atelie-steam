"""Risk register and limited geometric screening. No certification or universal limits."""
from project_brief import require,txt,validate_brief,digest
from structural_checks import geometry,identity

CRITERIA={
 'wood_analysis':dict(source='USDA FPL, Wood Handbook, 2021, chapter 9',url='https://research.fs.usda.gov/treesearch/62251',scope='Métodos analíticos de engenharia de madeira; propriedades e condições precisam ser justificadas.'),
 'toy_general':dict(source='Inmetro, RTQ Portaria 302/2021, FAQ atualizada em 27/05/2024',url='https://www.gov.br/inmetro/pt-br/acesso-a-informacao/perguntas-frequentes/avaliacao-da-conformidade/brinquedos/quais-sao-os-requisitos-gerais-exigidos-para-os-brinquedos',scope='Referência de riscos mecânicos, mau uso, bordas, fixadores e toxicidade; não afirmar certificação de DIY.'),
 'playground_scope':dict(source='Inmetro, FAQ sobre playground',url='https://www.gov.br/inmetro/pt-br/acesso-a-informacao/perguntas-frequentes/avaliacao-da-conformidade/brinquedos/quais-as-normas-referentes-a-brinquedos-de-playground',scope='Distinguir playground coletivo de brinquedo no escopo da regulamentação.'),
 'playground_opening':dict(source='CPSC Public Playground Safety Handbook, July 2025, B.2.4.1',url='https://www.cpsc.gov/s3fs-public/325_PublicPlaygroundSafetyHandbook2025_7-30-25.pdf',scope='Playground público; abertura completamente delimitada, não pelo chão. Triagem dimensional 3,5–9 pol. não substitui sondas e avaliação de todas as dimensões.',bounds_mm=[88.9,228.6])}

def review_safety_geometry(brief,project,risks,playground_benchmark=False,applicability_basis=''):
    b=validate_brief(brief);require(b['project_id']==project['project_id'] and b['ready_for_detailed_model'],'brief confirmado e compatível necessário');geometry(project)
    require(type(playground_benchmark) is bool and (not playground_benchmark or txt(applicability_basis)),'justificar aplicabilidade do benchmark de playground')
    u=brief['fields']['use']['value'];cls=b['class_choice'];required={'edges_and_points','material_finish','assembly_operations','connection_failure'}
    if cls in ('B','C'):required|={'tipping_sliding','lateral_racking'}
    if u['child_use']:required|={'foreseeable_misuse','entrapment','detachable_parts','pinching'}
    if u['human_load'] or cls=='C':required|={'human_load','fall','access_exit'}
    if u['anchored']:required.add('anchorage')
    require(isinstance(risks,list),'lista de riscos necessária');rows={};pending=[]
    ids={p['id'] for p in project['parts']}
    for r in risks:
        require(isinstance(r,dict) and set(r)=={'id','parts','scenario','control','verification','status','basis'} and txt(r['id']) and r['id'] not in rows and isinstance(r['parts'],list) and all(x in ids for x in r['parts']) and all(txt(r[x]) for x in ('scenario','control','verification','basis')) and r['status'] in ('pending','proposed','documented_check','not_applicable'),'registro de risco inválido')
        # Explicitly required risks cannot be dismissed by a generic N/A claim.
        if r['id'] in required and r['status']=='not_applicable':pending.append(r['id']+': justificar por avaliação específica; N/A não encerra risco obrigatório')
        elif r['status'] in ('pending','proposed'):pending.append(r['id']+': executar verificação e revisar controle')
        rows[r['id']]=r
    pending.extend(x+': cenário, controle e verificação ausentes' for x in sorted(required-set(rows)))
    from shapely.geometry import Polygon,box
    openings=[]
    for p in project['parts']:
        for i,(x,y,r) in enumerate(p.get('holes',[])):
            openings.append(dict(part=p['id'],id=f"{p['id']}-H{i+1:02d}",shape='circle',dimensions_mm=[2*r],local_center_mm=[x,y],depth_mm=p['thickness']))
        for i,coords in enumerate(p.get('cutouts',[])):
            poly=Polygon(coords);a,c,d,e=poly.bounds;w,h=d-a,e-c;rect=poly.symmetric_difference(box(a,c,d,e)).area<=1e-6
            openings.append(dict(part=p['id'],id=f"{p['id']}-C{i+1:02d}",shape='rectangle' if rect else 'polygon',dimensions_mm=[w,h],dimension_kind='opposing_sides' if rect else 'bounding_box_only',depth_mm=p['thickness']))
        for i,bore in enumerate(p.get('bores',[])):
            openings.append(dict(part=p['id'],id=f"{p['id']}-B{i+1:02d}",shape='bore',dimensions_mm=[bore['diameter']],depth_mm=bore['depth']))
    for o in openings:
        o['accessibility']='not_verified';o['benchmark']='not_applied'
        if playground_benchmark and o['shape'] in ('rectangle','circle'):
            o['benchmark']='potential_range' if any(88.9<v<228.6 for v in o['dimensions_mm']) else 'outside_simple_range_not_clearance'
        elif playground_benchmark:o['benchmark']='requires_specific_geometry'
        if u['child_use'] or playground_benchmark:pending.append(o['id']+': verificar abertura montada, acesso, profundidade e sondas aplicáveis; não liberar por faixa dimensional')
    return dict(**identity(project),brief_sha256=digest(brief),class_choice=cls,required_risks=sorted(required),risks=list(rows.values()),openings=openings,playground_benchmark=playground_benchmark,applicability_basis=applicability_basis,criteria=CRITERIA,pending=pending,record_coverage=required<=set(rows),fabrication_released=False,limitations=['Não mede vãos entre peças, raios reais, rebarbas, acessibilidade, componentes pequenos destacáveis, toxicidade ou aprisionamento com sondas. Aberturas de peças isoladas não equivalem às aberturas montadas. Registros de verificação são declarativos; não atestam conformidade.'])
