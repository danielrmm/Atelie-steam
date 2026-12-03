"""Contract for distinct physical concepts, independent of CAD and image generation."""
from connections import fingerprint


def review_concepts(brief, concepts, selected=None):
    required={'function','constraints','identity','pending'}
    if set(brief)!=required or not isinstance(brief['function'],str) or not brief['function'].strip():raise ValueError('brief incompleto')
    for k in required-{'function'}:
        if not isinstance(brief[k],list) or any(not isinstance(v,str) or not v.strip() for v in brief[k]):raise ValueError('lista inválida: '+k)
    if not brief['identity']:raise ValueError('identidade visual necessária')
    if not isinstance(concepts,list) or len(concepts)<2:raise ValueError('compare pelo menos duas alternativas relevantes')
    ids=set(); signatures=set()
    for c in concepts:
        if set(c)!={'id','name','form','layout','features','fabrication','risks','tradeoff'}:raise ValueError('conceito incompleto')
        if any(not isinstance(c[k],str) or not c[k].strip() for k in ('id','name','form','layout','tradeoff')) or c['id'] in ids:raise ValueError('ID ou descrição inválida')
        for k in ('features','fabrication','risks'):
            if not isinstance(c[k],list) or not c[k] or any(not isinstance(v,str) or not v.strip() for v in c[k]):raise ValueError('lista de conceito inválida')
        sig=(c['form'].strip().casefold(),c['layout'].strip().casefold())
        if sig in signatures:raise ValueError('conceitos repetem forma e arranjo')
        signatures.add(sig);ids.add(c['id'])
    if selected is not None and selected not in ids:raise ValueError('conceito selecionado inexistente')
    return dict(brief=brief,concepts=concepts,selected=selected,status='estudo_conceitual',limitations=['distinção semântica e viabilidade requerem revisão humana','sem aprovação dimensional, estrutural ou de fabricação'])


def link_concept(project, review, features):
    from project_cli import check
    check(project);r=review_concepts(review['brief'],review['concepts'],review['selected'])
    if not r['selected']:raise ValueError('selecione conceito')
    valid={p['id'] for p in project['parts']}; selected=next(c for c in r['concepts'] if c['id']==r['selected']); seen=set()
    for f in features:
        if set(f)!={'feature','parts','status','reason'} or f['feature'] not in selected['features'] or f['feature'] in seen or f['status'] not in ('modeled','visual_only','pending'):raise ValueError('rastreabilidade inválida')
        if not isinstance(f['parts'],list) or not set(f['parts'])<=valid or (f['status']=='modeled' and not f['parts']) or not isinstance(f['reason'],str) or not f['reason'].strip():raise ValueError('componentes ou justificativa inválidos')
        seen.add(f['feature'])
    if seen!=set(selected['features']):raise ValueError('atributos sem avaliação')
    return dict(project_id=project['project_id'],revision=project['revision'],project_sha256=fingerprint(project),concept=r,features=features,status='rastreabilidade_preliminar')
