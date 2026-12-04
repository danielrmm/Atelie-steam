"""Synthetic acceptance run through the installed-style entry point and native CAD."""
import argparse
import copy
import json
from pathlib import Path
from corrective_demo import fixture, proposed_construction, book_inputs
from requirements_registry import new_requirements
from workflow import run_workflow
from project_brief import require


def run_demo(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    b,parts,tech,construction=fixture()
    context=dict(kind='synthetic',basis='Demonstração 0.9.2: dados, ferramentas, materiais e confirmações simulados; não houve construção física.')
    registry=new_requirements(b['project_id'],[dict(id='USE',text='Miniatura estática de mesa, sem ocupação ou suporte de pessoas.',origin='user',status='active',introduced_revision=1,basis='Requisito apenas simulado para desenvolvimento',bindings=[dict(path='/fields/purpose/value',value=b['fields']['purpose']['value']),dict(path='/fields/use/value/human_load',value=False)])])
    def call(op,args):return run_workflow(b,dict(operation=op,arguments=args),root,timeout=120,requirements=registry,require_requirements=True)
    created=call('create_project',dict(project_id=b['project_id'],parts=parts));require(created['status']=='completed_preliminary','criação falhou: '+created['status'])
    initial=dict(project=created['result'],construction=construction,technical=tech)
    from project_cli import modify_project
    changed=copy.deepcopy(parts);changed[-1]['origin'][2]=76
    target=modify_project(created['result'],1,dict(parts=changed));newtech=copy.deepcopy(tech)
    newtech['transfers'] += [dict(**{'from':'TOP','to':pid},basis='Contato horizontal nominal após reposicionar teto') for pid in ('L','R')]
    candidate=dict(changes=dict(parts=changed),construction=proposed_construction(target,construction),technical=newtech,rationale='Reposicionar teto 1 mm para baixo até contato com as laterais.')
    options=[dict(id='OPT1',description='Rever alturas das laterais mantendo envelope',benefit='Permitir contato integral do teto',tradeoff='Novo corte e nova verificação das interfaces',basis='Alternativa geométrica de estudo, sem custo cotado'),dict(id='OPT2',description='Estudar apoio adicional modelado',benefit='Criar caminho de apoio independente',tradeoff='Mais material e ligações a especificar',basis='Conceito ainda não dimensionado')]
    corrected=call('run_corrective_plan',dict(brief=b,initial=initial,attempts=[candidate],context=context,alternatives=options,requirements=registry))
    require(corrected['status']=='targets_met_physical_pending','correção falhou: '+corrected['status'])
    current=corrected['result']['current'];book,plan=book_inputs(current['project'],current['construction'])
    documents=call('export_builder_documents',dict(project=current['project'],brief=b,book=book,construction=current['construction'],technical=current['technical'],execution_plan=plan,corrective_previous=initial,evidence_context=context,requirements=registry))
    require(documents['status']=='completed_preliminary','documentos falharam: '+documents['status'])
    from project_continuity import restore_project_session
    package=Path(documents['result']['directory'])/'retomada'/f"{b['project_id']}-R002-fonte"
    resumed=restore_project_session(package);require(resumed['project']==current['project'] and resumed['requirements']==registry,'retomada diverge')
    result=dict(software_version='0.9.2',evidence_context=context,created=created,corrected=corrected,documents=documents,source_package=str(package),resumed_integrity=resumed['audit']['integrity'],physical_tested=False,ipad_tested=False,fabrication_released=False)
    (root/'resultados-092.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('root');a=parser.parse_args();r=run_demo(a.root)
    print(json.dumps(dict(documents=r['documents']['result']['directory'],source_package=r['source_package'],targets_met=r['corrected']['result']['computational_targets_met'],resumed_integrity=r['resumed_integrity']),ensure_ascii=False))
