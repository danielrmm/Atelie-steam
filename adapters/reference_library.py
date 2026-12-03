"""0.8.2c: structured research handoff; no network, scraping or automatic evidence verification."""
import copy, csv, hashlib, json, re, unicodedata
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from datetime import date

HERE=Path(__file__).parent
FIELDS=('principios','componentes','materiais','dimensoes','tecnicas','ferramentas','unioes','mecanismos','montagem','limitacoes','riscos','adaptacoes')
CRITERIA=('viabilidade','seguranca','custo','materiais','ferramentas','complexidade','resistencia_durabilidade','acabamento','personalizacao','participacao_infantil','aprendizagem','recursos_atelie')
MODES=('explorar','pesquisar','analisar','comparar','adaptar','projetar','catalogar')

def nonempty(x):return isinstance(x,str) and bool(x.strip())
def need(ok,msg):
    if not ok:raise ValueError(msg)
def url_key(url):
    need(nonempty(url),'URL ausente');p=urlsplit(url)
    need(p.scheme in ('http','https') and p.hostname and not p.username and not p.password,'URL pública HTTP(S) necessária')
    # Do not remove semantic query parameters; strip only common campaign tracking.
    q=urlencode([(k,v) for k,v in parse_qsl(p.query,keep_blank_values=True) if not k.lower().startswith('utm_') and k.lower() not in ('fbclid','gclid')])
    host=p.netloc.lower();return urlunsplit((p.scheme.lower(),host,p.path or '/',q,''))
def registry():return json.loads((HERE/'reference_sources.json').read_text(encoding='utf8'))
def plan_reference_search(terms_pt,terms_en,specialty,mode='pesquisar',max_sources=5):
    need(mode in MODES and nonempty(specialty),'modo/especialidade inválidos')
    need(all(isinstance(a,list) and 1<=len(a)<=4 and all(nonempty(v) and len(v)<=180 for v in a) for a in (terms_pt,terms_en)), 'forneça 1–4 termos em português e inglês')
    need(type(max_sources) is int and 1<=max_sources<=10,'limite inválido')
    sources=registry()['sources'];chosen=[s for s in sources if specialty in s['specialties']]
    chosen.sort(key=lambda s:(s['priority'],s['id']!='instructables',s['id']))
    chosen=chosen[:max_sources]
    queries=[{'language':'pt','query':q} for q in terms_pt]+[{'language':'en','query':q} for q in terms_en]
    for s in chosen:queries.append({'language':'en','source':s['id'],'query':f"site:{s['domain']} {terms_en[0]}"})
    return {'mode':mode,'queries':queries,'sources':chosen,'execution':'planejado; agente deve pesquisar via web e registrar acesso real'}

def validate_reference(record):
    need(isinstance(record,dict),'registro inválido')
    for f in ('id','title','url','source','category','subcategory','complexity','child_participation','license','access','checked_on','selection'):
        need(nonempty(record.get(f)),f'campo necessário: {f}')
    need(re.fullmatch(r'[A-Za-z0-9_-]{1,64}',record['id']),'ID inválido')
    url_key(record['url']);date.fromisoformat(record['checked_on'])
    need(record['access'] in ('full','partial','snippet','unavailable','user_material'),'acesso inválido')
    need(record['selection'] in ('candidate','selected','used','rejected'),'seleção inválida')
    need(record.get('author') is None or nonempty(record['author']),'autor inválido')
    for f in ('materials','techniques','components','applications','related_projects'):
        need(isinstance(record.get(f),list) and all(nonempty(x) for x in record[f]),f'lista inválida: {f}')
    need(isinstance(record.get('notes'),str),'observações necessárias')
    claims=record.get('claims');need(isinstance(claims,list),'lista de evidências necessária')
    for c in claims:
        need(isinstance(c,dict) and c.get('field') in FIELDS and c.get('origin') in ('source','estimate','proposal','unknown') and nonempty(c.get('text')),'afirmação inválida')
        if c['origin']=='source':
            need(record['access']!='unavailable' and nonempty(c.get('locator')),'fato sem acesso/localizador')
            need(record['access']!='snippet' or c.get('scope')=='snippet','trecho não equivale a leitura completa')
        if c['origin'] in ('estimate','proposal'):need(nonempty(c.get('basis')),'estimativa/proposta sem premissa')
    return {'id':record['id'],'canonical_url':url_key(record['url']),'access':record['access'],'claims':len(claims),'uncovered_fields':sorted(set(FIELDS)-{c['field'] for c in claims}),'limitations':'valida estrutura, não autenticidade, licença ou veracidade'}

def compare_reference_solutions(references,alternatives):
    known={}
    for r in references:
        validate_reference(r);need(r['id'] not in known,'ID duplicado');known[r['id']]=r
    need(isinstance(alternatives,list) and 2<=len(alternatives)<=12,'2–12 alternativas')
    rows=[];seen=set()
    for a in alternatives:
        need(nonempty(a.get('id')) and a['id'] not in seen and nonempty(a.get('description')),'alternativa inválida');seen.add(a['id'])
        refs=a.get('references');need(isinstance(refs,list) and refs and all(r in known for r in refs),'referências inválidas')
        need(isinstance(a.get('criteria'),dict) and set(a['criteria'])==set(CRITERIA),'todos os critérios necessários')
        for k,v in a['criteria'].items():
            need(isinstance(v,dict) and v.get('rating') in ('favorable','unfavorable','unknown','not_applicable') and nonempty(v.get('reason')),'avaliação sem justificativa: '+k)
        safety=a['criteria']['seguranca']['rating'];need(safety!='not_applicable','segurança obrigatória')
        rows.append(dict(**a,disposition='blocked' if safety=='unfavorable' else 'needs_safety_review' if safety=='unknown' else 'candidate_only'))
    return {'alternatives':rows,'decision':'qualitativa; não escolher automaticamente; risco bloqueante não compensado por pontuação','limitations':'avaliações declaradas pelo agente, não ensaio ou cálculo de resistência'}

def catalog_references(records,existing=None):
    need(isinstance(records,list) and (existing is None or isinstance(existing,list)),'catálogo inválido')
    out=[];ids=set();urls=set();skipped=[]
    for r in (existing or [])+records:
        v=validate_reference(r)
        if r['selection'] not in ('selected','used'):skipped.append(r['id']);continue
        need(r['selection']!='used' or bool(r['related_projects']),'referência usada sem projeto')
        if r['id'] in ids or v['canonical_url'] in urls:
            need(any(x==r for x in out),'referência duplicada/divergente; reconciliar explicitamente');continue
        out.append(copy.deepcopy(r));ids.add(r['id']);urls.add(v['canonical_url'])
    return {'records':out,'skipped':skipped,'count':len(out),'storage':'privado; nenhuma gravação remota automática'}

def search_reference_catalog(records,query):
    need(nonempty(query),'consulta vazia')
    def norm(x):return ''.join(c for c in unicodedata.normalize('NFKD',x.casefold()) if not unicodedata.combining(c))
    words=norm(query).split();out=[]
    for r in catalog_references(records)['records']:
        s=norm(json.dumps(r,ensure_ascii=False));
        if all(w in s for w in words):out.append(r)
    return out

def link_reference_decisions(project,references,decisions):
    from project_cli import check
    from connections import fingerprint
    check(project);known={r['id']:r for r in references};need(len(known)==len(references),'ID duplicado')
    for r in references:validate_reference(r)
    need(isinstance(decisions,list) and decisions,'decisões necessárias')
    ids={p['id'] for p in project['parts']}
    for d in decisions:
        need(isinstance(d,dict) and nonempty(d.get('decision')) and nonempty(d.get('rationale')) and nonempty(d.get('pending')),'decisão incompleta')
        need(isinstance(d.get('references'),list) and d['references'] and all(x in known and known[x]['access']!='unavailable' for x in d['references']),'referências de decisão inválidas')
        need(isinstance(d.get('parts'),list) and all(x in ids for x in d['parts']),'peça desconhecida')
    return {'project_id':project['project_id'],'revision':project['revision'],'project_sha256':fingerprint(project),'references':copy.deepcopy(references),'decisions':copy.deepcopy(decisions),'status':'preliminar','limitations':'sidecar rastreável, não altera schema CAD nem aprova fabricação; recalcular ao mudar revisão'}
