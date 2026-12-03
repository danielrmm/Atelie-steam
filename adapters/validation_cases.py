"""Four synthetic regressions. No personal projects or approved construction plans."""
import copy,json,argparse
from pathlib import Path
from workflow import run_workflow

def panel(id,w,h,t,o,u=(1,0,0),n=(0,0,1),profile=None,cutouts=None):
    p=dict(id=id,name=id,profile=profile or [[0,0],[w,0],[w,h],[0,h]],thickness=t,origin=list(o),u=list(u),normal=list(n),blank=[w,h,t])
    if cutouts:p['cutouts']=cutouts
    return p

def fixture(name):
    from test_workflow import brief
    cls,w,d,h,t={'kombi':('C',900,600,850,15),'truck':('A',180,85,85,9),'bench':('B',600,280,320,18),'shelf':('B',450,220,500,15)}[name];pid='QA-'+name.upper()
    b=brief(pid,cls);b['class_choice']['evidence']='Confirmação simulada para regressão';b['fields']['dimensions_mm']['value']=[w,d,h];b['fields']['purpose']['value']='Estudo sintético '+name;b['fields']['tools']['value']=['serra','esquadro','lixa','furadeira']
    if name=='bench':
        parts=[panel('L',d,h-t,t,(0,0,0),(0,1,0),(1,0,0)),panel('R',d,h-t,t,(w-t,0,0),(0,1,0),(1,0,0)),panel('TOP',w,d,t,(0,0,h-t))];supports=['L','R'];transfers=[('TOP','L'),('TOP','R')];groups=[['L','R'],['TOP']];b['fields']['environment']['value']='externo';b['fields']['use']['value']['human_load']=True;b['fields']['loads']=dict(value='Carga humana demonstrativa',status='assumption',basis='ensaio sintético');point=[w/2,0,h];target='TOP'
    elif name in ('truck','kombi'):
        prof=[[0,0],[w,0],[w,(h-t)*.6],[w*.8,h-t],[w*.2,h-t],[0,(h-t)*.7]];cutouts=[[[w*.3,(h-t)*.4],[w*.6,(h-t)*.4],[w*.6,(h-t)*.7],[w*.3,(h-t)*.7]]] if name=='kombi' else None
        parts=[panel('BASE',w,d,t,(0,0,0)),panel('L',w,h-t,t,(w,0,t),(-1,0,0),(0,1,0),prof,cutouts),panel('R',w,h-t,t,(w,d-t,t),(-1,0,0),(0,1,0),prof,cutouts),panel('TOP',w*.6,d-2*t,t,(w*.2,t,h-t if name=='kombi' else t))];supports=['BASE'];transfers=[('L','BASE'),('R','BASE')]+([('TOP','BASE')] if name=='truck' else []);groups=[['BASE'],['L','R'],['TOP']];point=[w*.1,0,h*.3];target='L'
    else:
        parts=[panel('BASE',w,d,t,(0,0,0)),panel('L',d,h-2*t,t,(0,0,t),(0,1,0),(1,0,0)),panel('R',d,h-2*t,t,(w-t,0,t),(0,1,0),(1,0,0)),panel('TOP',w,d,t,(0,0,h-t))];supports=['BASE'];transfers=[('L','BASE'),('R','BASE'),('TOP','L'),('TOP','R')];groups=[['BASE'],['L','R'],['TOP']];point=[w/2,0,h];target='TOP';b['fields']['use']['value']['anchored']=True;b['fields']['support']['value']='piso plano; parede não caracterizada'
    cases=[dict(id='SELF',kind='self_weight',basis='peso próprio hipotético',forces=[]),dict(id='PUSH',kind='foreseeable_misuse',basis='força ilustrativa, não normativa',forces=[dict(part=target,point_mm=point,force_N=[0,-{'truck':1,'kombi':80,'bench':100,'shelf':40}[name],0],basis='teste')])]
    if name!='truck':cases.append(dict(id='USE',kind='intended_use',basis='carga ilustrativa',forces=[dict(part='TOP',point_mm=[w/2,d/2,h],force_N=[0,0,-{'bench':500,'kombi':200,'shelf':50}[name]],basis='teste')]))
    tech=dict(densities={p['id']:dict(kg_m3=600,status='assumption',basis='densidade hipotética') for p in parts},supports=supports,load_cases=cases,support_basis='plano rígido hipotético',min_margin_mm=0,transfers=[{'from':a,'to':b,'basis':'contato horizontal nominal'} for a,b in transfers],beam_checks=[],risks=[])
    book=dict(stages=[dict(title='Apresentação '+str(i+1),add=g,instruction='Apresentação a seco, sem fixação; não fabricar.',check='Conferir geometria.') for i,g in enumerate(groups)],inventory=dict(schema_version='1.0',revision=1,units='mm',stock=[dict(id='CH01',material='compensado',width=2440,height=1220,thickness=t,grain='none',status='usable',note='hipótese de teste, sem cotação')],tools=[]),assignments={p['id']:dict(material='compensado',grain='none',rotate=True) for p in parts},stock_basis='hypothetical',family=True,title='Estudo sintético '+name)
    return b,parts,tech,book

def run_case(name,root,documents=False):
    b,parts,tech,book=fixture(name);root=Path(root);root.mkdir(parents=True,exist_ok=True);result={'case':name,'synthetic':True,'fabrication_released':False}
    def call(brief,op,args):return run_workflow(brief,dict(operation=op,arguments=args),root,timeout=120)
    if name=='kombi':
        amb=copy.deepcopy(b);amb['class_choice']=dict(value=None,confirmed_by_user=False,evidence='');r=call(amb,'create_project',dict(project_id=b['project_id'],parts=parts));result['ambiguous']={k:r[k] for k in ('status','execution_mode','calls')};assert r['status']=='blocked_requirements' and not r['calls']
    r=call(b,'create_project',dict(project_id=b['project_id'],parts=parts));result['creation']={k:r[k] for k in ('status','execution_mode','maturity','directory')};assert r['status']=='completed_preliminary',r
    p=r['result'];r=call(b,'review_technical',dict(project=p,brief=b,**tech));result['technical_execution']={k:r[k] for k in ('status','execution_mode','directory')};assert r['status']=='requires_technical_revision',r
    q=r['technical'];result.update(parts=len(p['parts']),dimensions=r['maturity']['dimensions_mm'],mass_kg=q['mass']['mass_kg'],cases=[{'id':x['id'],'margin_mm':x['min_margin_mm']} for x in q['stability']['cases']],required_risks=q['safety']['required_risks'],openings=q['safety']['openings'],missing_load_paths=q['load_paths']['parts_without_path'],blockers=q['blockers']);(root/(name+'-result.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2))
    if documents:
        r=call(b,'export_builder_documents',dict(project=p,brief=b,book=book,technical=tech,template_ids=['L']));result['document_execution']={k:r[k] for k in ('status','execution_mode','directory')};assert r['status']=='completed_preliminary',r;result['documents']={k:r['result'][k] for k in ('directory','pages','template_pages','audit','maturity','fabrication_released')}
    (root/(name+'-result.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2));return result
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('case',choices=['kombi','truck','bench','shelf']);ap.add_argument('output');ap.add_argument('--documents',action='store_true');a=ap.parse_args();print(json.dumps(run_case(a.case,a.output,a.documents),ensure_ascii=False,indent=2))
