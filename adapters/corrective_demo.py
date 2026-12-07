"""Repeatable synthetic desk miniature. No measured stock or user confirmation."""
import argparse
import copy
import json
from pathlib import Path
from workflow import run_workflow
from project_brief import require

CONTEXT={'kind':'synthetic','basis':'Caso de desenvolvimento 0.9.1e.1. Classe, dimensões, usuários, apoio e ferramentas são simulados; estoque, densidade e construção física não confirmados.'}


def fixture():
    def field(value,status='confirmed'):
        return dict(value=value,status=status,basis='Entrada simulada de regressão; não é resposta do usuário.')
    brief=dict(project_id='QA-MINI-CORRECTIVE',class_choice=dict(value='A',confirmed_by_user=True,
        evidence='Confirmação exclusivamente simulada para testar o motor.'),fields=dict(
        purpose=field('Miniatura estática de carroceria de mesa, sem rodas, eixos ou peças pequenas.'),
        users=field(['adulto em ensaio de desenvolvimento']),environment=field('interno seco'),
        tools=field(['serra','esquadro','grampos','lixa']),experience=field('beginner'),
        dimensions_mm=field([180,85,86]),
        use=field(dict(occupiable=False,intended_climbing=False,human_load=False,child_use=False,ergonomic_fit=False,anchored=False)),
        support=field('mesa plana e rígida simulada'),location=field('Brasil; disponibilidade comercial não consultada'),
        budget=field(None,'pending'),deadline=field(None,'pending')))
    def panel(pid,name,w,h,o,u,n):
        return dict(id=pid,name=name,profile=[[0,0],[w,0],[w,h],[0,h]],thickness=9,
                    origin=o,u=u,normal=n,blank=[w,h,9])
    parts=[panel('BASE','Base',180,85,[0,0,0],[1,0,0],[0,0,1]),
           panel('L','Lateral esquerda',180,67,[180,0,9],[-1,0,0],[0,1,0]),
           panel('R','Lateral direita',180,67,[180,76,9],[-1,0,0],[0,1,0]),
           panel('TOP','Teto',180,85,[0,0,77],[1,0,0],[0,0,1])]
    tech=dict(densities={p['id']:dict(kg_m3=600,status='assumption',basis='Hipótese de regressão; material real não medido.') for p in parts},
              supports=['BASE'],support_basis='Plano rígido ideal, não medido.',min_margin_mm=0,
              load_cases=[dict(id='SELF',kind='self_weight',basis='Peso próprio hipotético.',forces=[]),
                          dict(id='PUSH',kind='other',basis='Empurrão ilustrativo; não é critério normativo.',
                               forces=[dict(part='L',point_mm=[90,0,76],force_N=[0,-1,0],basis='1 N hipotético para comparação entre revisões.')])],
              transfers=[dict(**{'from':pid,'to':'BASE'},basis='Contato horizontal nominal.') for pid in ('L','R')],beam_checks=[],risks=[])
    risks=[('edges_and_points','Arestas de madeira sem acabamento.','Adulto arredondar e remover farpas.','Inspecionar todas as bordas físicas e cantos após acabamento.'),
           ('material_finish','Substrato, cola e acabamento reais não caracterizados.','Confirmar material e instruções dos fabricantes.','Conferir ficha do substrato, adesivo e acabamento escolhido.'),
           ('assembly_operations','Corte e prensagem com conjunto instável.','Somente adulto; prender peças e ensaiar a seco.','Conferir acesso e retenção dos grampos antes de colar.'),
           ('connection_failure','Descolamento das uniões de borda.','Candidato: colagem; comparar reforço se ensaio não atender ao uso.','Ensaiar amostras de união e conferir adesão e rigidez do conjunto.')]
    tech['risks']=[dict(id=k,parts=[p['id'] for p in parts],scenario=s,control=c,verification=v,status='proposed',basis='Plano de verificação, ainda não executado fisicamente.') for k,s,c,v in risks]
    construction=dict(materials={p['id']:dict(material='compensado',source_kind='assumption',basis='Compensado nominal de 9 mm; não é estoque medido.',catalog_id=None,stock_status='unconfirmed',actual_thickness_mm=None,thickness_tol_mm=.15,cut_mode='fixed',allowance_mm=0) for p in parts},decisions=[],fit_checks=[])
    return brief,parts,tech,construction


def proposed_construction(project,previous):
    from connections import planar_contacts
    c=copy.deepcopy(previous)
    for i,row in enumerate(planar_contacts(project),1):
        pair=row['parts']
        c['decisions'].append(dict(parts=pair,method='glue',function='Fixar a borda longitudinal ao painel horizontal na miniatura estática.',
            rationale='Colagem proposta para estudo; não há fixador destacável. Resistência e travamento lateral exigem ensaio antes de escolher esta solução.',
            tools=['esquadro','grampos'],procedure='Apresentar a seco, alinhar extremidades longitudinais, confirmar contato integral, aplicar camada uniforme em uma superfície e manter pressionado.',
            inspection='Conferir contato contínuo, esquadro, alinhamento e ausência de abertura; testar primeiro em retalho.',
            spec=dict(adhesive_id='TEKBOND-MADEIRA-100',surface_preparation='Confirmar substrato seco, limpo e compatível conforme ficha técnica.',
                      pressing='Manter pressionado conforme fabricante; confirmar quantidade e acesso dos grampos por ensaio a seco.',
                      cure='Fabricante informa secagem total de 24 a 48 horas, variável com condições; conferir ficha e condições reais antes de manusear.',reinforcements=[])))
        c['fit_checks'].append(dict(id=f'ALIGN-{i:02d}',parts=pair,
            terms=[dict(id=pid,nominal=180,minus=.2,plus=.2,sign=1 if j==0 else -1,basis='Tolerância longitudinal hipotética de teste; confirmar capacidade de corte.') for j,pid in enumerate(pair)],
            limits=[-.5,.5],basis='Diferença entre comprimentos longitudinais das peças da mesma interface; não verifica folga transversal.',
            measurement_step='Conferir comprimento de ambas as peças e alinhamento das duas extremidades; medir espessura real e contato transversal separadamente.',
            bindings={pid:dict(part=pid,blank_axis=0) for pid in pair}))
    return c


def book_inputs(project,construction):
    stages=[dict(title='Base e montagem a seco',add=['BASE'],instruction='Identificar a base de 180 × 85 mm. Apoiar na mesa e apresentar as peças restantes sem cola.',check='Conferir a base e as espessuras medidas; parar se diferirem do CAD.'),
            dict(title='Laterais',add=['L','R'],instruction='Apresentar as duas laterais em bordas opostas da base. Conferir acesso dos grampos e esquadro; colagem permanece proposta até validar os materiais e amostras.',check='Conferir contato longitudinal de 180 mm, paralelismo e apoio das duas laterais.'),
            dict(title='Teto',add=['TOP'],instruction='Apresentar o teto sobre as duas laterais. A face inferior deve tocar ambas as bordas superiores, sem suspensão. Não fixar antes de resolver as pendências.',check='Conferir contato dos dois lados, esquadro e rigidez; não aplicar carga de uso.')]
    records=[dict(parts=d['parts'],method=d['method'],rationale=d['rationale'],reinforcements=[]) for d in construction['decisions']]
    book=dict(stages=stages,inventory=dict(schema_version='1.0',revision=1,units='mm',
        stock=[dict(id='CH01',material='compensado',width=600,height=400,thickness=9,grain='none',status='usable',note='Estoque hipotético de teste, não pertencente ao usuário.')],tools=[]),
        assignments={p['id']:dict(material='compensado',grain='none',rotate=True) for p in project['parts']},stock_basis='hypothetical',records=records,family=False,
        title='Caso sintético — miniatura estática',explosion={'BASE':[0,0,-15],'L':[0,-25,0],'R':[0,25,0],'TOP':[0,0,30]})
    plan=dict(difficulty='unknown',basis='Sequência proposta; sem avaliação por iniciante nem cronometragem.',
        purchases=[dict(item='Compensado nominal 9 mm',quantity=1,unit='retalho hipotético',unit_price_brl=None,basis='Alocação no estoque de teste; medir e cotar material real.'),
                   dict(item='Adesivo para madeira',quantity=1,unit='embalagem',unit_price_brl=None,basis='Candidato do catálogo; não adquirido nem quantificado por consumo.')],
        steps=[dict(stage=i,minutes=None,basis='Tempo não medido; ensaio e secagem separados.',adult=s['instruction'],child='none') for i,s in enumerate(stages,1)])
    return book,plan


def run_demo(root,documents=False):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    b,parts,t,c=fixture()
    def call(op,args):return run_workflow(b,dict(operation=op,arguments=args),root,timeout=120)
    created=call('create_project',dict(project_id=b['project_id'],parts=parts))
    require(created['status']=='completed_preliminary','criação nativa falhou: '+created['status'])
    old=created['result'];newparts=copy.deepcopy(old['parts']);newparts[-1]['origin'][2]=76
    modified=call('modify_project',dict(project=old,expected_revision=1,changes={'parts':newparts}))
    require(modified['status']=='completed_preliminary','alteração nativa falhou: '+modified['status'])
    new=modified['result'];newtech=copy.deepcopy(t)
    newtech['transfers'] += [dict(**{'from':'TOP','to':pid},basis='Teto reposicionado sobre a borda superior; compressão nominal.') for pid in ('L','R')]
    newcon=proposed_construction(new,c)
    before=dict(project=old,construction=c,technical=t);after=dict(project=new,construction=newcon,technical=newtech)
    cycle=call('review_corrective_cycle',dict(brief=b,previous=before,current=after,context=CONTEXT))
    require(cycle['status']=='requires_corrective_follow_up','esperavam-se pendências reais de materiais e ensaios')
    report=cycle['result'];result=dict(context=CONTEXT,creation=created['directory'],modification=modified['directory'],cycle=cycle['directory'],report=report,documents={})
    if documents:
        for label,item in [('before',before),('after',after)]:
            book,plan=book_inputs(item['project'],item['construction'])
            out=call('export_builder_documents',dict(project=item['project'],brief=b,book=book,construction=item['construction'],technical=item['technical'],
                execution_plan=plan,previous_project=old if label=='after' else None,template_ids=None,evidence_context=CONTEXT,corrective_previous=before if label=='after' else None))
            require(out['status']=='completed_preliminary','documentação nativa falhou: '+out['status'])
            result['documents'][label]=out['result']
    (root/'resumo-ciclo.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('output');parser.add_argument('--documents',action='store_true');args=parser.parse_args()
    result=run_demo(args.output,args.documents)
    print(json.dumps(dict(summary=str(Path(args.output)/'resumo-ciclo.json'),checks=result['report']['checks'],documents={k:v['directory'] for k,v in result['documents'].items()}),ensure_ascii=False,indent=2))
