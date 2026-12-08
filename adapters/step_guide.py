"""0.9.4 — guia passo a passo genérico, para qualquer tipo de projeto (circuito, costura, papelão, jardim,
reparo, marcenaria simples sem CAD). Formato inspirado nas boas práticas de comunidades maker
(Instructables, Manual Maker): introdução, materiais e ferramentas, muitos passos curtos com imagem e
conferência, encerramento. O guia organiza e confere o conteúdo; não inventa medidas, imagens nem testes."""
import hashlib, json, re
from pathlib import Path

KINDS = ('material', 'tool', 'component', 'consumable', 'safety')
KIND_PT = dict(material='Materiais', tool='Ferramentas', component='Componentes', consumable='Consumíveis', safety='Proteção')
LEVELS = ('iniciante', 'intermediário', 'avançado')
# Ações que nunca são tarefa da criança, em qualquer tipo de projeto.
ADULT_ONLY = ('cortar', 'corte', 'serra', 'serrar', 'furar', 'furadeira', 'parafusadeira', 'estilete', 'faca', 'solda', 'soldar',
              'ferro de solda', 'cola quente', 'solvente', 'tomada', '127 v', '220 v', 'rede elétrica', 'ensaio de carga', 'fogo', 'forno')
MAX_STEP_TEXT = 600


def _require(ok, msg):
    if not ok: raise ValueError(msg)


def _txt(x): return isinstance(x, str) and bool(x.strip())


def validate_guide(guide, base_dir=None):
    """Confere estrutura e regras; devolve avisos editoriais (não bloqueantes)."""
    g = guide; base = Path(base_dir) if base_dir else None
    _require(isinstance(g, dict), 'guia deve ser objeto')
    for k in ('title', 'summary', 'category', 'difficulty', 'supplies', 'steps'): _require(k in g, f'guia sem {k}')
    _require(_txt(g['title']) and _txt(g['summary']) and _txt(g['category']), 'título, resumo e categoria obrigatórios')
    _require(g['difficulty'] in LEVELS, 'dificuldade: iniciante, intermediário ou avançado')
    tr = g.get('time_range_min')
    _require(tr is None or (isinstance(tr, dict) and set(tr) == {'min', 'max', 'basis'} and 0 < tr['min'] <= tr['max'] and _txt(tr['basis'])), 'tempo: {min, max, basis} em minutos')
    _require(isinstance(g['supplies'], list) and g['supplies'], 'lista de materiais e ferramentas obrigatória')
    for s in g['supplies']:
        _require(isinstance(s, dict) and _txt(s.get('item')) and s.get('kind') in KINDS, 'item de material: {item, kind, quantity?, unit?, note?}')
    _require(isinstance(g['steps'], list) and 2 <= len(g['steps']) <= 80, 'entre 2 e 80 passos')
    warnings = []; images = []
    for i, st in enumerate(g['steps'], 1):
        _require(isinstance(st, dict) and _txt(st.get('title')) and _txt(st.get('text')), f'passo {i}: título e texto obrigatórios')
        if len(st['text']) > MAX_STEP_TEXT: warnings.append(f'passo {i}: texto longo ({len(st["text"])} caracteres); dividir em passos menores')
        if not st.get('images'): warnings.append(f'passo {i}: sem imagem; fotografar antes e depois ou usar uma vista do projeto')
        if not _txt(st.get('check')): warnings.append(f'passo {i}: sem conferência ("Confira: …")')
        for img in st.get('images') or []:
            _require(_txt(img), f'passo {i}: caminho de imagem inválido')
            if base is not None: _require((base / img).is_file(), f'passo {i}: imagem ausente: {img}')
            images.append(img)
        child = st.get('child_task')
        if child is not None:
            _require(_txt(child), f'passo {i}: tarefa da criança vazia')
            low = child.casefold()
            bad = [w for w in ADULT_ONLY if re.search(r'(?<!\w)' + re.escape(w) + r'(?!\w)', low)]
            _require(not bad, f'passo {i}: tarefa da criança inclui ação exclusiva do adulto ({", ".join(bad)})')
    for k in ('safety', 'sources'):
        _require(g.get(k) is None or isinstance(g[k], list), f'{k} deve ser lista')
    for s in g.get('sources') or []: _require(isinstance(s, dict) and _txt(s.get('title')) and _txt(s.get('url')), 'fonte: {title, url}')
    if not g.get('safety'): warnings.append('sem seção de segurança')
    if 'circuit' in g['category'].casefold() and not g.get('diagram'):
        warnings.append('circuito sem esquema elétrico (campo diagram); foto não substitui o esquema')
    if g.get('diagram') is not None:
        _require(_txt(g['diagram']), 'diagram: caminho da imagem do esquema')
        if base is not None: _require((base / g['diagram']).is_file(), f"esquema ausente: {g['diagram']}")
        images.append(g['diagram'])
    return dict(warnings=warnings, images=images, steps=len(g['steps']))


def _check(t): return re.sub(r'^\s*confira\s*:\s*', '', t, flags=re.I)


def to_markdown(g):
    """Texto pronto para publicar numa comunidade maker (estrutura: introdução, materiais, passos, encerramento)."""
    L = [f"# {g['title']}", '', g['summary'], '', f"Categoria: {g['category']} · Dificuldade: {g['difficulty']}"]
    if g.get('time_range_min'): L.append(f"Tempo estimado: {g['time_range_min']['min']}–{g['time_range_min']['max']} min ({g['time_range_min']['basis']})")
    L += ['', '## Materiais e ferramentas']
    for kind in KINDS:
        rows = [s for s in g['supplies'] if s['kind'] == kind]
        if rows:
            L.append(f"\n**{KIND_PT[kind]}**")
            L += [f"- {s['item']}" + (f" — {s['quantity']} {s.get('unit', '')}".rstrip() if s.get('quantity') is not None else '') + (f" ({s['note']})" if s.get('note') else '') for s in rows]
    if g.get('safety'): L += ['', '## Segurança'] + [f'- {x}' for x in g['safety']]
    if g.get('diagram'): L += ['', '## Esquema', f"![esquema]({g['diagram']})"]
    for i, st in enumerate(g['steps'], 1):
        L += ['', f"## Passo {i}: {st['title']}", '', st['text']]
        L += [f'![passo {i}]({img})' for img in st.get('images') or []]
        L += [f"> Dica: {x}" for x in st.get('notes') or []] + [f"> Atenção: {x}" for x in st.get('warnings') or []]
        if st.get('check'): L.append(f"Confira: {_check(st['check'])}")
        if st.get('child_task'): L.append(f"Criança: {st['child_task']}")
        if st.get('adult_only'): L.append('Somente adulto.')
    if g.get('closing'): L += ['', '## Uso e cuidados', g['closing']]
    if g.get('sources'): L += ['', '## Fontes'] + [f"- [{s['title']}]({s['url']})" for s in g['sources']]
    return '\n'.join(L) + '\n'


def export_step_guide(guide, root, base_dir=None):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.colors import HexColor
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, KeepTogether, Table, TableStyle, PageBreak
    from html import escape
    check = validate_guide(guide, base_dir); g = guide; base = Path(base_dir) if base_dir else Path('.')
    import unicodedata
    slug = re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', g['title'].casefold()).encode('ascii', 'ignore').decode()).strip('-')[:60] or 'guia'
    out = Path(root) / slug; _require(not out.exists(), 'guia já exportado nesta pasta'); out.mkdir(parents=True)
    ink = HexColor('#193e3c'); accent = HexColor('#2f5b55')
    H1 = ParagraphStyle('h1', fontName='Helvetica-Bold', fontSize=22, leading=26, textColor=ink, spaceAfter=8)
    H2 = ParagraphStyle('h2', fontName='Helvetica-Bold', fontSize=14, leading=18, textColor=ink, spaceBefore=12, spaceAfter=6)
    B = ParagraphStyle('b', fontName='Helvetica', fontSize=10.5, leading=15, spaceAfter=4)
    N = ParagraphStyle('n', parent=B, fontSize=9.5, leading=13, textColor=accent, leftIndent=8)
    W = ParagraphStyle('w', parent=N, textColor=HexColor('#a32d2d'))
    P = lambda t, st=B: Paragraph(escape(str(t)), st)

    def img(path, maxw=460, maxh=260):
        from reportlab.lib.utils import ImageReader
        ir = ImageReader(str(base / path)); w, h = ir.getSize(); k = min(maxw / w, maxh / h, 1.0)
        return Image(str(base / path), w * k, h * k)
    flow = [P(g['title'], H1), P(g['summary'])]
    meta = f"Categoria: {g['category']} · Dificuldade: {g['difficulty']}"
    if g.get('time_range_min'): meta += f" · Tempo: {g['time_range_min']['min']}–{g['time_range_min']['max']} min ({g['time_range_min']['basis']})"
    flow.append(P(meta, N))
    if g.get('cover_image'): flow += [Spacer(1, 8), img(g['cover_image'], 480, 320)]
    flow.append(P('Materiais e ferramentas', H2))
    for kind in KINDS:
        rows = [s for s in g['supplies'] if s['kind'] == kind]
        if not rows: continue
        data = [[P(KIND_PT[kind], ParagraphStyle('th', parent=B, fontName='Helvetica-Bold')), P('Qtd.', ParagraphStyle('th2', parent=B, fontName='Helvetica-Bold')), P('Observação', ParagraphStyle('th3', parent=B, fontName='Helvetica-Bold'))]]
        data += [[P(s['item']), P(f"{s['quantity']} {s.get('unit', '')}".strip() if s.get('quantity') is not None else '—'), P(s.get('note') or '')] for s in rows]
        t = Table(data, colWidths=[230, 70, 190]); t.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 0.3, HexColor('#9fb3ad')), ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e3ece8')), ('VALIGN', (0, 0), (-1, -1), 'TOP')]))
        flow += [t, Spacer(1, 6)]
    if g.get('safety'): flow += [P('Segurança', H2)] + [P('• ' + x) for x in g['safety']]
    if g.get('diagram'): flow += [P('Esquema', H2), img(g['diagram'], 480, 360)]
    for i, st in enumerate(g['steps'], 1):
        block = [P(f"Passo {i}: {st['title']}", H2), P(st['text'])]
        block += [img(x) for x in st.get('images') or []]
        block += [P('Dica: ' + x, N) for x in st.get('notes') or []] + [P('Atenção: ' + x, W) for x in st.get('warnings') or []]
        if st.get('check'): block.append(P('Confira: ' + _check(st['check']), N))
        if st.get('child_task'): block.append(P('Criança: ' + st['child_task'], N))
        if st.get('adult_only'): block.append(P('Somente adulto.', W))
        flow.append(KeepTogether(block))
    if g.get('closing'): flow += [P('Uso e cuidados', H2), P(g['closing'])]
    if g.get('sources'): flow += [P('Fontes', H2)] + [P(f"{s['title']} — {s['url']}", N) for s in g['sources']]
    pdf = out / 'guia.pdf'
    SimpleDocTemplate(str(pdf), pagesize=A4, leftMargin=48, rightMargin=48, topMargin=48, bottomMargin=48, title=g['title']).build(flow)
    # Imagens copiadas para imagens/ para o guia.md e o guia.json funcionarem fora da pasta de trabalho.
    import copy, shutil
    gm = copy.deepcopy(g); moved = {}
    def mv(path):
        if path not in moved:
            dst = Path('imagens') / f'{len(moved) + 1:02d}-{Path(path).name}'; (out / 'imagens').mkdir(exist_ok=True)
            shutil.copy2(base / path, out / dst); moved[path] = dst.as_posix()
        return moved[path]
    for k in ('cover_image', 'diagram'):
        if gm.get(k): gm[k] = mv(gm[k])
    for st in gm['steps']: st['images'] = [mv(x) for x in st.get('images') or []]
    (out / 'guia.md').write_text(to_markdown(gm), encoding='utf-8')
    (out / 'guia.json').write_text(json.dumps(gm, ensure_ascii=False, indent=2), encoding='utf-8')
    from pypdf import PdfReader
    files = {x.relative_to(out).as_posix(): hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(out.rglob('*')) if x.is_file()}
    return dict(directory=str(out), pages=len(PdfReader(str(pdf)).pages), steps=check['steps'], warnings=check['warnings'], files=files)
