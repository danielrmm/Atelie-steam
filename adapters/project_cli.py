"""Interface local JSON para agentes. Sem rede, sem autenticação ou servidor MCP."""
from pathlib import Path
import sys, json, re, copy, math, argparse, tempfile, os
_here=Path(__file__).resolve()
_candidates=[_here.parents[1]/'plugin/skills/parametric-cad/scripts',_here.parents[2]/'scripts']
_scripts=next((p for p in _candidates if (p/'paineis_livres.py').is_file()),None)
if _scripts is None:raise FileNotFoundError('scripts CAD não encontrados no checkout nem no plugin instalado')
sys.path.insert(0,str(_scripts))
from paineis_livres import house, validate, export
from jsonschema import Draft202012Validator
SCHEMA=json.loads(Path(__file__).with_name('project.schema.json').read_text())
V=Draft202012Validator(SCHEMA)
PARAMS=dict(w=450,d=400,e=320,t=15,r=100,o=20,door=180)

def check(p):
    V.validate(p)
    def finite(x):
        if isinstance(x,float) and not math.isfinite(x): raise ValueError('número não finito')
        if isinstance(x,dict):
            for v in x.values(): finite(v)
        if isinstance(x,list):
            for v in x: finite(v)
    finite(p)
    if p['kind']=='house' and p['parts']!=json.loads(json.dumps(house(**p['parameters']))): raise ValueError('parâmetros e componentes divergentes')
    shapes=validate(p['parts']);check_components(p,shapes);return shapes

def check_components(p,shapes):
    """Componentes que não são madeira (lastro, pés, ferragens): massa e caixa declaradas, sem sólido CAD."""
    comps=p.get('components') or [];ids={x['id'] for x in p['parts']}
    if len({c['id'] for c in comps})!=len(comps) or any(c['id'] in ids for c in comps): raise ValueError('ID de componente duplicado ou igual a peça')
    if not comps: return
    boxes=[s.BoundingBox() for s,_ in shapes];lo=[min(getattr(b,a+'min') for b in boxes) for a in 'xyz'];hi=[max(getattr(b,a+'max') for b in boxes) for a in 'xyz']
    for c in comps:
        if c['attached_to'] not in ids: raise ValueError(c['id']+': attached_to deve ser uma peça do projeto')
        if any(c['center_mm'][i]-c['box_mm'][i]/2<lo[i]-1e-6 or c['center_mm'][i]+c['box_mm'][i]/2>hi[i]+1e-6 for i in range(3)): raise ValueError(c['id']+': componente fora do envelope das peças')

def create_project(project_id, parameters=None, parts=None, components=None):
    if (parameters is None)==(parts is None): raise ValueError('forneça parâmetros da casinha ou peças livres')
    params={**PARAMS,**parameters} if parameters is not None else None
    p=dict(schema_version='1.0',project_id=project_id,revision=1,units='mm',kind='house' if params is not None else 'freeform',parameters=params,parts=house(**params) if params is not None else parts,status='preliminar')
    if components: p['components']=components
    p=json.loads(json.dumps(p,allow_nan=False));check(p);return p

def modify_project(project, expected_revision, changes):
    check(project)
    if expected_revision!=project['revision']: raise ValueError('conflito de revisão')
    p=copy.deepcopy(project);changes=dict(changes)
    if 'components' in changes:
        comps=changes.pop('components')
        if comps: p['components']=comps
        else: p.pop('components',None)
        if not changes and p['kind']!='house': changes=None
    if p['kind']=='house':
        if set(changes or {})-set(PARAMS): raise ValueError('parâmetro desconhecido')
        p['parameters'].update(changes or {});p['parts']=house(**p['parameters'])
    elif changes is not None:
        if set(changes)!={'parts'}: raise ValueError('modo livre: forneça a lista completa de peças (e, se quiser, components)')
        p['parts']=changes['parts']
    p['revision']+=1
    p=json.loads(json.dumps(p,allow_nan=False));check(p);return p

def verify_project(project):
    shapes=check(project)
    from connections import fingerprint
    boxes=[s.BoundingBox() for s,a in shapes]
    dimensions=[max(getattr(b,axis+'max') for b in boxes)-min(getattr(b,axis+'min') for b in boxes) for axis in ('x','y','z')]
    return dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),dimensions_mm=dimensions,parts=len(shapes),volume_mm3=sum(s.Volume() for s,a in shapes),interferences=0,status='verificado_geometricamente',limitations=['sem ensaio físico','fixações e resistência não verificadas'])

def export_project(project, root):
    check(project);root=Path(root);root.mkdir(parents=True,exist_ok=True)
    dest=root/f"{project['project_id']}-R{project['revision']:03d}"
    if dest.exists(): raise FileExistsError('revisão já exportada; não sobrescrever')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage=Path(tmp)/'export';stage.mkdir();result=export(project['parts'],stage)
        (stage/'revision.json').write_text(json.dumps(project,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
        if project.get('components'):
            import csv
            with open(stage/'componentes.csv','w',newline='',encoding='utf-8') as fh:
                w=csv.writer(fh);w.writerow(['id','nome','tipo','massa_kg','centro_mm','caixa_mm','preso_a','status','base'])
                for c in project['components']:w.writerow([c['id'],c['name'],c['kind'],c['mass_kg'],' '.join(f'{v:g}' for v in c['center_mm']),' x '.join(f'{v:g}' for v in c['box_mm']),c['attached_to'],c['status'],c['basis']])
        # mkdir reserva o destino, impedindo substituição de revisão existente.
        dest.mkdir();
        try:
            for item in stage.iterdir(): os.replace(item,dest/item.name)
        except Exception:
            import shutil;shutil.rmtree(dest);raise
    return dict(directory=str(dest),verification=result,files=sorted(x.name for x in dest.iterdir()))

def dispatch(req, root):
    op=req['operation']; args=req.get('arguments',{})
    if op=='create_project': return create_project(**args)
    if op=='modify_project': return modify_project(**args)
    if op=='verify_project': return verify_project(**args)
    if op=='export_project': return export_project(root=root,**args)
    if op=='render_model':
        from render_project import render_model
        return render_model(root=root,**args)
    if op in ('validate_inventory','plan_cut','compare_alternatives','assess_processes'):
        import fabrication
        return getattr(fabrication,op)(**args)
    if op=='export_cut_plan':
        from render_cut_plan import export_cut_plan
        return export_cut_plan(root=root,**args)
    if op in ('review_connections','audit_delivery'):
        import connections
        return getattr(connections,op)(**args)
    if op in ('model_connections','plan_cleat_stock'):
        import physical_connections
        return getattr(physical_connections,op)(**args)
    if op in ('model_hardware','export_hardware'):
        import hardware
        return hardware.model_hardware(**args) if op=='model_hardware' else hardware.export_hardware(root=root,**args)
    if op=='export_hardware_guide':
        from hardware_guide import export_hardware_guide
        return export_hardware_guide(root=root,**args)
    if op=='export_connection_guide':
        from connection_guide import export_connection_guide
        return export_connection_guide(root=root,**args)
    if op in ('plan_reference_search','validate_reference','compare_reference_solutions','catalog_references','search_reference_catalog','link_reference_decisions'):
        import reference_library
        return getattr(reference_library,op)(**args)
    if op in ('review_concepts','link_concept'):
        import concept_design
        return getattr(concept_design,op)(**args)
    if op=='render_solid':
        from render_solid import render_solid
        return render_solid(root=root,**args)
    if op=='export_visual_guide':
        from visual_guide import export_visual_guide
        return export_visual_guide(root=root,**args)
    if op in ('review_assembly','export_assembly_manual'):
        import assembly_manual
        return assembly_manual.review_assembly(**args) if op=='review_assembly' else assembly_manual.export_assembly_manual(root=root,**args)
    if op in ('plan_materials','audit_fabrication_book','export_fabrication_book'):
        import fabrication_book
        return fabrication_book.export_fabrication_book(root=root,**args) if op=='export_fabrication_book' else getattr(fabrication_book,op)(**args)
    if op in ('search_material_catalog','tolerance_stack','select_screw_candidates','review_construction','propose_connection_methods'):
        import construction_design
        return getattr(construction_design,op)(**args)
    if op in ('estimate_mass','screen_stability','beam_screen','review_technical'):
        import structural_checks
        return getattr(structural_checks,op)(**args)
    if op=='export_print_templates':
        from print_templates import export_print_templates
        return export_print_templates(root=root,**args)
    if op in ('export_step_guide','validate_guide'):
        import step_guide as m
        return m.export_step_guide(root=root,**args) if op=='export_step_guide' else m.validate_guide(**args)
    if op in ('export_builder_documents','audit_builder_documents','review_execution_plan'):
        import builder_documents as m
        return getattr(m,op)(root=root,**args) if op=='export_builder_documents' else getattr(m,op)(**args)
    if op=='review_safety_geometry':
        from safety_geometry import review_safety_geometry
        return review_safety_geometry(**args)
    if op=='review_corrective_cycle':
        from corrective_cycle import review_corrective_cycle
        return review_corrective_cycle(**args)
    if op=='run_corrective_plan':
        from corrective_runner import run_corrective_plan
        return run_corrective_plan(**args)
    if op=='export_project_package':
        from project_continuity import export_project_package
        return export_project_package(root=root,**args)
    raise ValueError('operação desconhecida')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('request');parser.add_argument('--output-root',default='exports');a=parser.parse_args()
    try:
        request=json.loads(Path(a.request).read_text(encoding='utf-8'));result=dispatch(request,a.output_root)
        print(json.dumps({'ok':True,'result':result},ensure_ascii=False,allow_nan=False));return 0
    except Exception as e:
        print(json.dumps({'ok':False,'error':type(e).__name__,'message':str(e)},ensure_ascii=False));return 1
if __name__=='__main__':sys.exit(main())
