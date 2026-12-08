"""Brief and revision records for the guarded workflow; no CAD dependency."""
import hashlib,json,math,re
CLASSES={'A':'mesa/miniatura','B':'chão/móvel','C':'ocupável ou escalável por intenção'}
FIELDS={'purpose','users','environment','tools','experience','dimensions_mm','use','use_profile','support','location','budget','deadline','ergonomics','loads','sheet','stock'}
REQUIRED={'purpose','users','environment','tools','experience','dimensions_mm','use','support','location'}
STATES={'confirmed','measured','assumption','pending','not_applicable'}
# Vocabulário canônico usado pelos métodos de união e pelo caderno. Nomes livres são normalizados.
TOOLS=('serra','serra com capacidade angular confirmada','furadeira','parafusadeira','grampos','esquadro','trena','régua-guia','bancada','lixadeira','lixa','EPI')
TOOL_ALIASES={'serra tico-tico':['serra'],'tico-tico':['serra'],'serra circular':['serra'],'esquadrejadeira':['serra'],'serrote':['serra'],'serra de bancada':['serra'],
 'furadeira/parafusadeira':['furadeira','parafusadeira'],'furadeira e parafusadeira':['furadeira','parafusadeira'],'parafusadeira/furadeira':['furadeira','parafusadeira'],
 'grampo':['grampos'],'sargento':['grampos'],'sargentos':['grampos'],'grampos de aperto rápido':['grampos'],'grampo de aperto rápido':['grampos'],'grampo c':['grampos'],
 'régua guia':['régua-guia'],'regua-guia':['régua-guia'],'regua guia':['régua-guia'],'guia de corte':['régua-guia'],'cavalete':['bancada'],'cavaletes':['bancada'],
 'lixadeira orbital':['lixadeira'],'lixas':['lixa'],'taco de lixar':['lixa'],'óculos de proteção':['EPI'],'protetor auricular':['EPI'],'máscara':['EPI'],'trena metálica':['trena']}
SHEET_KEYS={'material','format_mm','thickness_mm','thickness_status','source'}
# Estoque genérico: chapa (sheet), tábua (board), sarrafo/ripa/barra (stick) ou outro; quem corta muda o caderno.
STOCK_KEYS={'kind','material','size_mm','thickness_mm','thickness_status','source','cut_by'}
STOCK_KINDS=('sheet','board','stick','other')
CUT_BY=('self','supplier','mixed')
SAW_TYPES={'serra tico-tico':'tico-tico','tico-tico':'tico-tico','serra circular':'circular','esquadrejadeira':'bancada','serra de bancada':'bancada','serrote':'serrote'}

def normalize_tools(values):
    """Converte nomes livres no vocabulário canônico; nomes desconhecidos voltam em unknown."""
    require(isinstance(values,list) and all(txt(x) for x in values),'ferramentas: lista de textos')
    out=[];unknown=[];saws=[];canon={t.lower():t for t in TOOLS}
    for v in values:
        k=' '.join(v.strip().lower().split())
        names=[canon[k]] if k in canon else TOOL_ALIASES.get(k)
        if names is None:unknown.append(v);continue
        out.extend(x for x in names if x not in out)
        if k in SAW_TYPES and SAW_TYPES[k] not in saws:saws.append(SAW_TYPES[k])
    return dict(tools=out,unknown=unknown,saws=saws)

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def txt(x):return isinstance(x,str) and bool(x.strip())
def positive(x):return type(x) in (int,float) and math.isfinite(x) and x>0

def validate_brief(brief):
    require(isinstance(brief,dict) and set(brief)=={'project_id','class_choice','fields'},'brief: project_id, class_choice, fields')
    pid=brief['project_id'];require(isinstance(pid,str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,39}',pid),'project_id inválido')
    c=brief['class_choice'];require(isinstance(c,dict) and set(c)=={'value','confirmed_by_user','evidence'},'classe: value, confirmed_by_user, evidence')
    require(c['value'] is None or c['value'] in CLASSES,'classe inválida')
    require(type(c['confirmed_by_user']) is bool and (not c['confirmed_by_user'] or (c['value'] in CLASSES and txt(c['evidence']))),'confirmação exige classe e registro da resposta')
    f=brief['fields'];require(isinstance(f,dict) and set(f)<=FIELDS,'campos desconhecidos')
    required=set(REQUIRED);issues=[];questions=[];assumptions=[];optional=[]
    if not c['confirmed_by_user']:issues.append('classe não confirmada');questions.append('O objeto é de mesa, de chão ou ocupável/escalável? Confirme a escala e finalidade.')
    for k,r in f.items():
        require(isinstance(r,dict) and set(r)=={'status','value','basis'} and r['status'] in STATES and txt(r['basis']),f'{k}: status, value e basis obrigatórios')
        st=r['status'];v=r['value']
        if st in ('pending','not_applicable'):require(v is None,f'{k}: valor deve ser nulo quando pendente/não aplicável');continue
        require(v is not None,f'{k}: falta valor')
        if st=='assumption':assumptions.append(k)
        if k=='dimensions_mm':require(isinstance(v,list) and len(v)==3 and all(positive(x) for x in v),'dimensões máximas XYZ em mm positivas')
        elif k=='tools':require(isinstance(v,list) and all(txt(x) for x in v) and len(v)==len(set(v)),'tools: lista sem duplicatas')
        elif k=='sheet':require(isinstance(v,dict) and set(v)==SHEET_KEYS and txt(v['material']) and isinstance(v['format_mm'],list) and len(v['format_mm'])==2 and all(positive(x) for x in v['format_mm']) and positive(v['thickness_mm']) and v['thickness_status'] in ('measured','nominal_to_measure') and txt(v['source']),'sheet: material, format_mm [C,L], thickness_mm, thickness_status (measured|nominal_to_measure) e source')
        elif k=='stock':
            require(isinstance(v,list) and v and len(v)<=20,'stock: lista de itens de estoque')
            for it in v:require(isinstance(it,dict) and set(it)==STOCK_KEYS and it['kind'] in STOCK_KINDS and txt(it['material']) and isinstance(it['size_mm'],list) and 1<=len(it['size_mm'])<=2 and all(positive(x) for x in it['size_mm']) and positive(it['thickness_mm']) and it['thickness_status'] in ('measured','nominal_to_measure') and txt(it['source']) and it['cut_by'] in CUT_BY,'stock: kind (sheet|board|stick|other), material, size_mm ([C,L] ou [C]), thickness_mm, thickness_status, source, cut_by (self|supplier|mixed)')
        elif k=='experience':require(v in ('beginner','intermediate','advanced'),'experiência inválida')
        elif k=='use':require(isinstance(v,dict) and set(v)=={'occupiable','intended_climbing','human_load','child_use','ergonomic_fit','anchored'} and all(type(x) is bool for x in v.values()),'use: seis flags booleanas explícitas')
        elif k=='use_profile':
            require(isinstance(v,dict) and set(v)=={'mode','user_position','weight_support','floor','seat','secondary_modes','basis'} and v['mode'] in ('stationary','pushed','foot_propelled','ride_on') and v['user_position'] in ('inside','outside','on_top','none') and v['weight_support'] in ('ground','structure','none') and type(v['floor']) is bool and type(v['seat']) is bool and isinstance(v['secondary_modes'],list) and all(txt(x) for x in v['secondary_modes']) and txt(v['basis']),'perfil de uso incompleto')
        elif k=='users':require(isinstance(v,list) and len(v)>0 and all(txt(x) for x in v),'users: lista de perfis, sem dados pessoais necessários')
        elif k in ('budget','deadline'):require(txt(v),f'{k}: texto com unidade/prazo')
        else:require(txt(v),f'{k}: descrição necessária')
    u=f.get('use',{});uv=u.get('value') if u.get('status') not in ('pending','not_applicable') else None
    profile=f.get('use_profile',{});pv=profile.get('value') if profile.get('status') not in ('pending','not_applicable') else None
    ground_walk=isinstance(pv,dict) and pv['mode']=='foot_propelled' and pv['user_position']=='inside' and pv['weight_support']=='ground' and not pv['floor'] and not pv['seat'] and profile.get('status') in ('confirmed','measured')
    if isinstance(pv,dict):
        if pv['mode']=='foot_propelled' and not ground_walk:issues.append('andar com pés no chão exige perfil confirmado: usuário dentro, apoio no chão, sem piso nem assento')
        if isinstance(uv,dict) and pv['weight_support']=='structure' and not uv['human_load']:issues.append('perfil com peso sustentado pela estrutura exige carga humana')
        if ground_walk and isinstance(uv,dict) and (not uv['occupiable'] or uv['human_load'] or uv['anchored']):issues.append('modo andar: ocupação interna sem suporte intencional do peso e sem ancoragem fixa')
    if isinstance(uv,dict):
        if uv['occupiable'] or uv['intended_climbing']:
            if c['value']!='C':issues.append('uso ocupável/escalável incompatível com classe A/B')
            if not uv['human_load'] and not (ground_walk and not uv['intended_climbing']):issues.append('ocupação/escalada intencional exige declarar carga humana')
        elif c['value']=='C':issues.append('classe C sem ocupação/escalada intencional declarada')
        if uv['human_load'] or c['value']=='C':required.add('loads')
        if uv['ergonomic_fit'] or c['value']=='C':required.add('ergonomics')
        if c['value']=='A' and uv['human_load']:issues.append('classe A incompatível com suporte de carga humana intencional')
        if u['status'] not in ('confirmed','measured'):issues.append('confirme uso, ocupação e cargas pretendidas; não inferir')
    if c['value']=='C':required.update(('loads','ergonomics'))
    if c['value'] in ('B','C'):
        resolved=lambda name:f.get(name,{}).get('status') in ('confirmed','measured','assumption','not_applicable')
        if not resolved('stock') and not resolved('sheet'):issues.append('requisito não resolvido: stock (chapa, tábua, sarrafo ou outro; o campo sheet antigo também vale)')
    tv=f.get('tools',{});tools_norm=None
    if tv.get('status') not in (None,'pending','not_applicable') and isinstance(tv.get('value'),list):
        tools_norm=normalize_tools(tv['value'])
        if tools_norm['unknown']:optional.append('ferramentas fora do vocabulário canônico (não contam para os métodos de união): '+', '.join(tools_norm['unknown'])+' (use: '+', '.join(TOOLS)+')')
    sv=f.get('sheet',{})
    if sv.get('status') not in (None,'pending','not_applicable') and isinstance(sv.get('value'),dict) and sv['value']['thickness_status']=='nominal_to_measure':optional.append('sheet: medir a espessura real antes de cortar e regenerar o CAD se diferir')
    st=f.get('stock',{})
    if st.get('status') not in (None,'pending','not_applicable') and isinstance(st.get('value'),list) and any(x['thickness_status']=='nominal_to_measure' for x in st['value']):optional.append('stock: medir a espessura real antes de cortar e regenerar o CAD se diferir')
    for k in sorted(FIELDS):
        r=f.get(k)
        if k in required and (r is None or r['status'] in ('pending','not_applicable')):
            issues.append('requisito não resolvido: '+k);questions.append(k+': '+(r['basis'] if r else 'informar ou propor hipótese fundamentada, se aplicável'))
        elif k not in required and (r is None or r['status']=='pending'):optional.append(k)
    # No unsupported assumptions about the existence of tools, actual users or installation surface.
    for k in ('tools','users','support','dimensions_mm'):
        if k in f and f[k]['status']=='assumption':issues.append('confirmar dado real: '+k)
    if (c['value']=='C' or (isinstance(uv,dict) and uv['ergonomic_fit'])) and f.get('ergonomics',{}).get('status') not in ('confirmed','measured'):issues.append('medir/confirmar ergonomia para o usuário')
    return dict(project_id=pid,brief_sha256=digest(brief),tools_normalized=tools_norm,class_choice=c['value'],class_confirmed=c['confirmed_by_user'],ready_for_detailed_model=not issues,issues=issues,questions=questions,assumptions=sorted(assumptions),optional_pending=optional,limitations=['confirmação é registro declarativo da conversa, não identidade autenticada','não comprova resistência, segurança, disponibilidade comercial ou fabricação'])

def compare_revisions(previous,current):
    require(previous['project_id']==current['project_id'] and current['revision']==previous['revision']+1,'revisões devem ser consecutivas do mesmo projeto')
    old={p['id']:p for p in previous['parts']};new={p['id']:p for p in current['parts']}
    changed=[]
    for k in sorted(old.keys()&new.keys()):
        keys=sorted(x for x in old[k].keys()|new[k].keys() if old[k].get(x)!=new[k].get(x))
        if keys:changed.append(dict(id=k,fields=keys))
    return dict(project_id=current['project_id'],from_revision=previous['revision'],to_revision=current['revision'],previous_sha256=digest(previous),current_sha256=digest(current),added=sorted(new.keys()-old.keys()),removed=sorted(old.keys()-new.keys()),changed=changed,parameters_changed=previous.get('parameters')!=current.get('parameters'))

def readiness(brief,project=None,verified=None,audit=None):
    r=validate_brief(brief);level='M1' if r['ready_for_detailed_model'] else 'M0';issues=list(r['issues']);geo=False;bounds_ok=False;bounds=None
    if project is not None:
        require(project['project_id']==brief['project_id'],'brief de outro projeto')
        if verified and verified.get('project_sha256')==digest(project) and verified.get('status')=='verificado_geometricamente':
            geo=True;bounds=verified.get('dimensions_mm');maxima=brief['fields'].get('dimensions_mm',{}).get('value')
            bounds_ok=isinstance(bounds,list) and isinstance(maxima,list) and len(bounds)==len(maxima)==3 and all(positive(x) and x<=m+1e-6 for x,m in zip(bounds,maxima))
            if not bounds_ok:issues.append('modelo excede ou não comprova envelope máximo confirmado; revisar dimensões')
            if level=='M1' and bounds_ok:level='M2'
        else:issues.append('falta verificação geométrica nativa desta revisão')
    return dict(project_id=brief['project_id'],brief_sha256=r['brief_sha256'],project_sha256=digest(project) if project else None,revision=project['revision'] if project else None,maturity=level,geometry_verified=geo,envelope_ok=bounds_ok,dimensions_mm=bounds,document_integrity=(audit or {}).get('document_integrity'),issues=issues,next_required=['M3: decisões de engenharia, materiais, juntas e tolerâncias','M4: documentação executiva','M5: verificações estruturais e de segurança aplicáveis','M6: protótipo/inspeção física'],fabrication_released=False)
