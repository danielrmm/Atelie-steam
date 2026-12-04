"""Recompute consecutive revisions; distinguish improvement from physical proof."""
from project_brief import compare_revisions, digest, require, txt


def evidence_context(value=None):
    if value is None:
        return {'kind': 'unspecified', 'basis': 'Origem da evidência não informada.'}
    require(isinstance(value, dict) and set(value) == {'kind', 'basis'}
            and value['kind'] in ('synthetic', 'user_project', 'unspecified')
            and txt(value['basis']), 'contexto de evidência inválido')
    return dict(value)


def review_corrective_cycle(brief, previous, current, context):
    from construction_design import review_construction
    from structural_checks import review_technical

    context = evidence_context(context)
    for item in (previous, current):
        require(isinstance(item, dict) and set(item) == {'project', 'construction', 'technical'},
                'cada revisão exige project, construction e technical')
        require(isinstance(item['construction'], dict) and isinstance(item['technical'], dict),
                'entradas construtivas e técnicas obrigatórias')
        require(not {'project', 'brief', 'construction'} & set(item['technical'])
                and not {'project', 'brief'} & set(item['construction']),
                'não duplicar projeto/brief nas análises')
    history = compare_revisions(previous['project'], current['project'])
    old_parts={p['id']:p for p in previous['project']['parts']}
    new_parts={p['id']:p for p in current['project']['parts']}
    changes=[dict(part=row['id'],field=field,before=old_parts[row['id']].get(field),after=new_parts[row['id']].get(field))
             for row in history['changed'] for field in row['fields']]
    # Comparison is intentionally narrow: changed loading needs a new study.
    for key in ('densities', 'supports', 'load_cases', 'support_basis', 'beam_checks', 'use_cases'):
        require(previous['technical'].get(key) == current['technical'].get(key),
                'comparação exige a mesma base de análise: ' + key)
    require(current['technical']['min_margin_mm'] >= previous['technical']['min_margin_mm'],
            'não reduzir margem solicitada para declarar melhoria')

    def analyze(item):
        p = item['project']
        c = review_construction(brief, p, **item['construction'])
        t = review_technical(brief, p, construction=item['construction'], **item['technical'])
        return dict(project_sha256=digest(p), revision=p['revision'], construction=c, technical=t)

    before, after = analyze(previous), analyze(current)
    impact=dict(mass_kg=dict(before=before['technical']['mass']['mass_kg'],after=after['technical']['mass']['mass_kg']),
                worst_static_margin_mm=dict(before=min(x['min_margin_mm'] for x in before['technical']['stability']['cases']),after=min(x['min_margin_mm'] for x in after['technical']['stability']['cases'])),
                stiffness='não calculada por esta comparação',basis='Mesmas cargas, densidades e apoios; equilíbrio estático de corpo rígido.')
    checks = []

    def check(identifier, title, old, new, scope):
        old, new = sorted(old), sorted(new)
        checks.append(dict(id=identifier, title=title, before_pending=old, after_pending=new,
                           resolved=sorted(set(old) - set(new)), introduced=sorted(set(new) - set(old)),
                           state='computationally_resolved' if old and not new else
                           'still_pending' if new else 'no_pending_in_scope', scope=scope,
                           physical_verification='pending'))

    check('compression_paths', 'Caminhos de compressão até a base',
          before['technical']['load_paths']['parts_without_path'],
          after['technical']['load_paths']['parts_without_path'],
          'Grafo CAD de contatos horizontais descendentes; não verifica resistência das uniões.')
    check('stability', 'Casos fora da margem de equilíbrio solicitada',
          [x['id'] for x in before['technical']['stability']['cases'] if not x['within_requested_margin']],
          [x['id'] for x in after['technical']['stability']['cases'] if not x['within_requested_margin']],
          'Mesmo carregamento e densidades; corpo rígido ideal, sem atrito ou deformação.')
    check('connection_decisions', 'Contatos sem decisão construtiva',
          [' / '.join(x) for x in before['construction']['undecided']],
          [' / '.join(x) for x in after['construction']['undecided']],
          'Cobertura declarativa das interfaces atuais; não comprova adesão ou capacidade.')
    blocks = list(dict.fromkeys(after['construction']['blockers'] + after['technical']['blockers']))
    return dict(project_id=brief['project_id'], revision=current['project']['revision'],
                project_sha256=digest(current['project']), brief_sha256=digest(brief),
                inputs_sha256=digest(dict(previous=previous, current=current, context=context)),
                evidence_context=context, history=history, geometry_changes=changes,before=before, after=after, checks=checks,impact=impact,
                blockers=blocks, computational_checks_complete=not blocks,
                corrective_cycle_complete=False, physical_verification='pending',
                fabrication_released=False,
                limitations=['Dados sintéticos não comprovam um projeto do usuário.' if context['kind'] == 'synthetic'
                             else 'Origem das entradas é declarativa e exige conferência.',
                             'Remoção de um bloqueio textual não é verificação física.',
                             'Não promove M4, M5 ou M6 nem libera fabricação.'])
