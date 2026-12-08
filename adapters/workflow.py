"""Guarded conversation entry point. Legacy low-level CLI remains for experiments."""
import argparse,json,sys,tempfile,os
from pathlib import Path
from project_brief import validate_brief,readiness,compare_revisions,digest
from environment_check import probe,call_native,engine_identity

def run_workflow(brief,request,root,timeout=180,construction=None,require_construction=False,technical=None,require_technical_screen=False,requirements=None,require_requirements=False,previous_requirements=None):
    gate=validate_brief(brief);root=Path(root);root.mkdir(parents=True,exist_ok=True);run=Path(tempfile.mkdtemp(prefix=brief['project_id']+'-exec-',dir=root));r=dict(brief=gate,execution_mode='not_run',status='blocked_requirements',calls=[],fabrication_released=False)
    (run/'brief.json').write_text(json.dumps(brief,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    (run/'request.json').write_text(json.dumps(request,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    def finish():
        tmp=run/'workflow-report.tmp';tmp.write_text(json.dumps(r,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8');os.replace(tmp,run/'workflow-report.json');return dict(directory=str(run),**r)
    op=request.get('operation');a=request.get('arguments',{})
    if op not in ('create_project','modify_project','export_fabrication_book','review_construction','review_technical','export_builder_documents','review_corrective_cycle','run_corrective_plan','export_project_package'):raise ValueError('operação de alto nível não suportada')
    p_for_gate=a.get('initial',{}).get('project',{}) if op=='run_corrective_plan' else a.get('current',{}).get('project',{}) if op=='review_corrective_cycle' else a.get('project',{})
    pid=a.get('project_id') if op=='create_project' else p_for_gate.get('project_id')
    if pid!=brief['project_id']:raise ValueError('brief pertence a outro projeto')
    if op in ('review_construction','review_technical','export_builder_documents','review_corrective_cycle','run_corrective_plan','export_project_package') and a.get('brief')!=brief:raise ValueError('brief da revisão construtiva diverge do fluxo')
    if type(require_construction) is not bool or type(require_technical_screen) is not bool:raise ValueError('gates devem ser booleanos')
    if require_technical_screen:require_construction=True
    r.update(operation=op,request_sha256=digest(request),maturity=readiness(brief))
    if type(require_requirements) is not bool:raise ValueError('require_requirements deve ser booleano')
    if op in ('export_builder_documents','run_corrective_plan','export_project_package'):
        if requirements is None:requirements=a.get('requirements')
        elif a.get('requirements')!=requirements:raise ValueError('requisitos da operação divergem do fluxo')
    if requirements is not None:
        from requirements_registry import review_requirements,compare_registries
        target_revision=1 if op=='create_project' else p_for_gate.get('revision')
        if op=='modify_project' and target_revision is not None:target_revision+=1
        r['requirements']=review_requirements(requirements,brief,target_revision,None if op in ('create_project','modify_project') else (p_for_gate or None))
        (run/'requirements.json').write_text(json.dumps(requirements,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
        if not r['requirements']['consistent']:r.update(status='blocked_requirement_conflict');return finish()
        if previous_requirements is not None:
            r['requirements_history']=compare_registries(previous_requirements,requirements)
            (run/'previous-requirements.json').write_text(json.dumps(previous_requirements,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
        elif op=='modify_project' and require_requirements:
            r.update(status='blocked_requirements',requirements_issue='recuperar o registro anterior para conferir a continuidade antes de modificar');return finish()
    elif require_requirements or op=='export_project_package':
        r.update(status='blocked_requirements',requirements_issue='recuperar requirements.json do projeto ou registrar explicitamente os requisitos antes de continuar');return finish()
    if not gate['ready_for_detailed_model']:return finish()
    # Persist progress before launching native processes; interruption is never success.
    r.update(status='preflight_running',execution_mode='not_run');finish()
    # The actual book invocation checks the book stack; avoid rendering a second book first.
    # For a full independent smoke test use preflight(mode='book').
    r['preflight']=probe('cad',min(timeout,60))
    if not r['preflight']['native_available']:
        r.update(execution_mode='unavailable',status='blocked_environment',degraded_label='MODO DEGRADADO — motor principal não executado; não entregar caderno normal.');return finish()
    def native(req,label):
        r.update(status='native_running',execution_mode='in_progress',current_operation=req['operation']);finish()
        c=call_native(req,run,label,timeout);result=c.pop('result');r['calls'].append(c);finish();return result if c['ok'] else None
    def verify(p,label):return native(dict(operation='verify_project',arguments=dict(project=p)),label)
    if op=='export_builder_documents':
        if construction is not None or technical is not None or require_construction or require_technical_screen:raise ValueError('fornecer construção e triagem nas entradas de export_builder_documents; esta entrega permanece estudo')
        p=a['project'];v=verify(p,'01-verify');r['maturity']=readiness(brief,p,v)
        if r['maturity']['maturity']!='M2':r.update(status='blocked_geometry_or_envelope',execution_mode='native_failed' if v is None else 'native');return finish()
    if op=='export_fabrication_book':
        p=a['project'];v=verify(p,'01-verify');r['maturity']=readiness(brief,p,v)
        if r['maturity']['maturity']!='M2':r.update(status='blocked_geometry_or_envelope',execution_mode='native_failed' if v is None else 'native');return finish()
    if op=='export_fabrication_book' and (construction is not None or require_construction):
        if not isinstance(construction,dict) or set(construction)-{'materials','decisions','fit_checks','catalog','hardware_result'}:
            r.update(status='blocked_construction',execution_mode='native',construction_issue='fornecer especificações da revisão');return finish()
        report=native(dict(operation='review_construction',arguments=dict(brief=brief,project=p,**construction)),'01-construction');r['construction']=report
        if report is None or (require_construction and not report.get('specification_complete')):
            r.update(status='blocked_construction',execution_mode='native_failed' if report is None else 'native');return finish()
        if require_construction:
            # The current PDF consumes legacy records, not the full construction sidecar.
            actual=a.get('assignments',{});specs={x['part']:x['specification'] for x in report['materials']};expected=report.get('legacy_connection_report')
            actual_records=a.get('records') or [];expected_records=[] if expected is None else [dict(parts=x['parts'],method=x['method'],rationale=x['rationale'],reinforcements=x.get('reinforcements',[])) for x in expected['contacts'] if x.get('method')]
            def canonical(records):
                return sorted([dict(parts=sorted(x['parts']),method=x['method'],rationale=x['rationale'],reinforcements=sorted(x.get('reinforcements',[]))) for x in records],key=lambda x:x['parts'])
            compatible=expected is not None and set(actual)==set(specs) and all(actual[k].get('material')==specs[k]['material'] for k in specs) and canonical(actual_records)==canonical(expected_records) and a.get('hardware_result')==construction.get('hardware_result') and a.get('stock_basis') in ('measured','purchase_quote')
            if not compatible:
                r.update(status='blocked_construction',execution_mode='native',construction_issue='materiais, origem do estoque, conexões ou ferragens do caderno divergem da revisão construtiva');return finish()
        r['maturity']['maturity']=report['maturity']
    if op=='export_fabrication_book' and (technical is not None or require_technical_screen):
        if not isinstance(technical,dict) or set(technical)&{'brief','project','construction'}:
            r.update(status='blocked_technical',execution_mode='native',technical_issue='fornecer entradas técnicas da revisão, sem duplicar brief/CAD/construção');return finish()
        t=native(dict(operation='review_technical',arguments=dict(brief=brief,project=p,construction=construction,**technical)),'01-technical');r['technical']=t
        if t is None or (require_technical_screen and t.get('blockers')):
            r.update(status='blocked_technical',execution_mode='native_failed' if t is None else 'native');return finish()
    result=native(request,'02-'+op)
    if result is None:
        r.update(status='native_failed',execution_mode='native_failed',degraded_label='MODO DEGRADADO — execução principal falhou; não substituir silenciosamente.');return finish()
    if op=='export_fabrication_book':
        r['maturity']=readiness(brief,p,v,result.get('audit'));r['result']=result
        if r.get('construction',{}):r['maturity']['maturity']=r['construction']['maturity']
        bookdir=Path(result.get('directory','')).resolve()
        if result.get('audit',{}).get('document_integrity') is not True or not bookdir.is_relative_to((run/'outputs').resolve()) or not (bookdir/'caderno.pdf').is_file() or not (bookdir/'manifesto.json').is_file():r.update(status='document_integrity_failed',execution_mode='native');return finish()
    elif op=='export_builder_documents':
        r['result']=result;r['maturity']['maturity']=result['maturity'];bookdir=Path(result.get('directory','')).resolve()
        if result.get('audit',{}).get('document_integrity') is not True or not bookdir.is_relative_to((run/'outputs').resolve()) or not all((bookdir/n).is_file() for n in ('caderno-construtor.pdf','anexo-tecnico.pdf','mapa-furacao.pdf','manifesto.json')):r.update(status='document_integrity_failed',execution_mode='native');return finish()
    elif op=='export_project_package':
        r['result']=result
        if not result.get('audit',{}).get('integrity'):r.update(status='document_integrity_failed',execution_mode='native');return finish()
    elif op=='run_corrective_plan':
        r['result']=result;r['maturity']=result['attempts'][-1]['cycle']['after']['technical']['maturity']
        r.update(status=result['status'],execution_mode='native',engine=engine_identity());return finish()
    elif op=='review_corrective_cycle':
        r['result']=result;r['maturity']=result['after']['technical']['maturity']
        if result['blockers']:r.update(status='requires_corrective_follow_up',execution_mode='native');return finish()
    elif op=='review_technical':
        r['technical']=result;r['result']=result;r['maturity']=result['maturity']
        if result['blockers']:r.update(status='requires_technical_revision',execution_mode='native');return finish()
    elif op=='review_construction':
        r['construction']=result;r['result']=result;r['maturity']={**result['geometry'],'maturity':result['maturity']}
        if not result['specification_complete']:r.update(status='requires_construction_revision',execution_mode='native');return finish()
    else:
        p=result;v=verify(p,'03-verify');r['maturity']=readiness(brief,p,v);r['result']=p
        if op=='modify_project':r['revision_history']=compare_revisions(a['project'],p)
        if requirements is not None:
            from requirements_registry import review_requirements
            r['requirements']=review_requirements(requirements,brief,p['revision'],p)
            if not r['requirements']['consistent']:r.update(status='blocked_requirement_conflict',execution_mode='native');return finish()
        if r['maturity']['maturity']!='M2':r.update(status='requires_revision',execution_mode='native_failed' if v is None else 'native');return finish()
    r.pop('current_operation',None);r.update(status='completed_preliminary',execution_mode='native',engine=engine_identity());return finish()

def main():
    parser=argparse.ArgumentParser(description='Fluxo 0.9.1e: verifique antes de modelar/entregar.');parser.add_argument('request');parser.add_argument('--output-root',default='exports');a=parser.parse_args()
    try:
        req=json.loads(Path(a.request).read_text(encoding='utf-8'));op=req['operation'];args=req.get('arguments',{})
        if op=='preflight':result=probe(**args);ok=result['native_available']
        elif op=='validate_brief':result=validate_brief(**args);ok=True
        elif op in ('new_requirements','amend_requirements','confirm_requirements','review_requirements','compare_registries'):
            import requirements_registry
            result=getattr(requirements_registry,op)(**args);ok=True
        elif op in ('restore_project_session','audit_project_package','prepare_step_view'):
            import project_continuity
            if op=='prepare_step_view':args=dict(args,root=a.output_root)
            result=getattr(project_continuity,op)(**args);ok=result.get('integrity',True)
        elif op in ('validate_guide','export_step_guide'):
            import step_guide
            result=step_guide.validate_guide(**args) if op=='validate_guide' else step_guide.export_step_guide(root=a.output_root,**args);ok=True
        elif op=='run_workflow':result=run_workflow(root=a.output_root,**args);ok=result['status']=='completed_preliminary'
        else:raise ValueError('operação desconhecida')
        print(json.dumps(dict(ok=ok,result=result),ensure_ascii=False,allow_nan=False));return 0 if ok else 2
    except Exception as e:print(json.dumps(dict(ok=False,error=type(e).__name__,message=str(e)),ensure_ascii=False));return 1
if __name__=='__main__':sys.exit(main())
