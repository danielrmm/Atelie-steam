"""Portable, replayable requirements; user decisions are recorded, never inferred."""
import copy
import re
from project_brief import digest, require, txt


def entry(value):
    require(isinstance(value, dict) and set(value) == {'id', 'text', 'origin', 'status', 'introduced_revision', 'basis', 'bindings'}, 'requisito incompleto')
    require(isinstance(value['id'], str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,39}', value['id']), 'ID de requisito inválido')
    require(all(txt(value[k]) for k in ('text', 'basis')) and value['origin'] in ('user', 'assumption', 'reference') and value['status'] in ('active', 'pending', 'retired'), 'origem/estado do requisito inválido')
    require(type(value['introduced_revision']) is int and value['introduced_revision'] > 0 and isinstance(value['bindings'], list), 'revisão/vínculos inválidos')
    seen = set()
    for b in value['bindings']:
        require(isinstance(b, dict) and set(b) == {'path', 'value'} and isinstance(b['path'], str) and re.fullmatch(r'/fields/[a-z_]+/value(?:/[a-z_]+)?', b['path']) and b['path'] not in seen, 'vínculo deve apontar para valor explícito do brief')
        digest(b['value']); seen.add(b['path'])
    return copy.deepcopy(value)


def new_requirements(project_id, entries):
    require(isinstance(project_id, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,39}', project_id), 'project_id inválido')
    require(isinstance(entries, list) and entries, 'registre ao menos o uso principal')
    result = dict(schema_version='1.0', project_id=project_id, version=1, baseline=[entry(x) for x in entries], events=[])
    current_requirements(result)
    return result


def current_requirements(registry):
    require(isinstance(registry, dict) and set(registry) == {'schema_version', 'project_id', 'version', 'baseline', 'events'} and registry['schema_version'] == '1.0', 'registro de requisitos inválido')
    require(isinstance(registry['project_id'], str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,39}', registry['project_id']), 'project_id inválido')
    require(isinstance(registry['baseline'], list) and registry['baseline'] and isinstance(registry['events'], list) and type(registry['version']) is int and registry['version'] == len(registry['events']) + 1, 'versão/histórico de requisitos inválido')
    rows = {}; last_revision = 1
    for x in registry['baseline']:
        x = entry(x); require(x['id'] not in rows, 'requisito duplicado'); rows[x['id']] = x
        last_revision = max(last_revision, x['introduced_revision'])
    for i, event in enumerate(registry['events'], 2):
        require(isinstance(event, dict) and set(event) == {'version', 'project_revision', 'changes'} and event['version'] == i and type(event['project_revision']) is int and event['project_revision'] >= last_revision and isinstance(event['changes'], list) and event['changes'], 'evento de requisitos inválido')
        last_revision = event['project_revision']; changed = set()
        for change in event['changes']:
            require(isinstance(change, dict) and set(change) == {'before', 'after', 'user_evidence'}, 'alteração de requisito inválida')
            after = entry(change['after']); identifier = after['id']; before = rows.get(identifier)
            require(identifier not in changed and change['before'] == before and after != before, 'histórico de requisitos inconsistente')
            changed.add(identifier)
            if before:
                require(after['introduced_revision'] == before['introduced_revision'] and after['origin'] == before['origin'], 'não reescrever origem/revisão de entrada')
                if before['origin'] == 'user': require(txt(change['user_evidence']), 'alteração de requisito do usuário exige registrar sua decisão')
            else: require(after['introduced_revision'] == last_revision, 'novo requisito deve registrar a revisão atual')
            require(change['user_evidence'] is None or txt(change['user_evidence']), 'evidência inválida')
            rows[identifier] = after
    return list(rows.values())


def amend_requirements(registry, expected_version, project_revision, replacements, user_decisions=None):
    current = {x['id']: x for x in current_requirements(registry)}
    require(type(expected_version) is int and expected_version == registry['version'], 'conflito de versão de requisitos')
    require(isinstance(replacements, list) and replacements, 'alterações obrigatórias')
    decisions = user_decisions or {}; require(isinstance(decisions, dict), 'decisões inválidas')
    result = copy.deepcopy(registry); changes = []
    for replacement in replacements:
        x = entry(replacement)
        changes.append(dict(before=current.get(x['id']), after=x, user_evidence=decisions.get(x['id'])))
    result['version'] += 1
    result['events'].append(dict(version=result['version'], project_revision=project_revision, changes=changes))
    current_requirements(result)
    return result


def review_requirements(registry, brief, revision=None):
    rows = current_requirements(registry)
    require(registry['project_id'] == brief['project_id'], 'requisitos de outro projeto')
    issues = []
    for x in rows:
        if revision is not None:
            require(type(revision) is int and revision >= x['introduced_revision'], 'registro de requisitos posterior ao projeto')
        if x['status'] == 'pending': issues.append(x['id'] + ': resolver requisito pendente')
        if x['status'] != 'active': continue
        for binding in x['bindings']:
            actual = brief
            try:
                for key in binding['path'].split('/')[1:]: actual = actual[key]
            except (KeyError, TypeError): actual = {'missing': True}
            # JSON booleans and numbers must not compare as interchangeable.
            if digest(actual) != digest(binding['value']):
                issues.append(x['id'] + ': brief contradiz ' + binding['path'])
    if revision is not None and registry['events']:
        require(registry['events'][-1]['project_revision'] <= revision, 'histórico de requisitos posterior ao projeto')
    return dict(project_id=registry['project_id'], version=registry['version'], registry_sha256=digest(registry), entries=rows, issues=issues, consistent=not issues, limitations=['Origem e decisão do usuário são registros declarativos, não autenticação.', 'Vínculos conferem valores estruturados; não interpretam automaticamente todo texto ou CAD.'])


def compare_registries(previous, current):
    current_requirements(previous); current_requirements(current)
    require(previous['project_id'] == current['project_id'] and previous['baseline'] == current['baseline'] and current['events'][:len(previous['events'])] == previous['events'] and current['version'] >= previous['version'], 'registro anterior foi substituído ou perdeu histórico')
    return dict(previous_sha256=digest(previous), current_sha256=digest(current), added_events=current['version'] - previous['version'], history_preserved=True)
