"""Execute up to three explicit CAD redesigns and recheck the same analytical basis."""
import copy
from project_brief import digest, require, txt
from requirements_registry import review_requirements


def run_corrective_plan(brief, initial, attempts, context, alternatives, targets=None, requirements=None):
    from project_cli import modify_project
    from corrective_cycle import review_corrective_cycle, evidence_context
    from construction_design import review_construction
    from structural_checks import review_technical
    context = evidence_context(context)
    require(isinstance(attempts, list) and 1 <= len(attempts) <= 3, 'fornecer entre uma e três correções explícitas')
    require(isinstance(alternatives, list) and 2 <= len(alternatives) <= 3 and all(isinstance(x, dict) and set(x) == {'id', 'description', 'benefit', 'tradeoff', 'basis'} and all(txt(v) for v in x.values()) for x in alternatives) and len({x['id'] for x in alternatives}) == len(alternatives), 'registrar duas ou três alternativas fundamentadas')
    targets = ['compression_paths', 'stability', 'connection_decisions'] if targets is None else targets
    require(isinstance(targets, list) and targets and len(set(targets)) == len(targets) and set(targets) <= {'compression_paths', 'stability', 'connection_decisions'}, 'metas computacionais inválidas')
    require(isinstance(initial, dict) and set(initial) == {'project', 'construction', 'technical'}, 'revisão inicial incompleta')
    if requirements is not None: require(review_requirements(requirements, brief, initial['project']['revision'])['consistent'], 'requisitos contraditórios')
    # Analyze the baseline before changing geometry. No successful final state is inferred.
    baseline = dict(construction=review_construction(brief, initial['project'], **initial['construction']), technical=review_technical(brief, initial['project'], construction=initial['construction'], **initial['technical']))
    previous = copy.deepcopy(initial); reports = []; met = False
    for candidate in attempts:
        require(isinstance(candidate, dict) and set(candidate) == {'changes', 'construction', 'technical', 'rationale'} and txt(candidate['rationale']), 'correção deve conter alterações CAD e entradas completas')
        changed = modify_project(previous['project'], previous['project']['revision'], candidate['changes'])
        require(changed['parts'] != previous['project']['parts'], 'correção não alterou a geometria')
        current = dict(project=changed, construction=candidate['construction'], technical=candidate['technical'])
        report = review_corrective_cycle(brief, previous, current, context)
        reports.append(dict(rationale=candidate['rationale'], cycle=report, revision=current))
        met = all(not row['after_pending'] for row in report['checks'] if row['id'] in targets)
        previous = current
        if met: break
    return dict(project_id=brief['project_id'], inputs_sha256=digest(dict(brief=brief, initial=initial, attempts=attempts, context=context, alternatives=alternatives, targets=targets, requirements=requirements)), evidence_context=context, baseline=baseline, attempts=reports, current=previous, targets=targets, computational_targets_met=met, status='targets_met_physical_pending' if met else 'choose_alternative', alternatives=[] if met else alternatives, remaining_blockers=reports[-1]['cycle']['blockers'], project_resolved=False, physical_verification='pending', fabrication_released=False, limitations=['O motor executa alterações explícitas; não escolhe autonomamente uma solução estrutural universal.', 'Meta computacional atendida não comprova resistência, impacto, torção ou ensaio físico.'])
