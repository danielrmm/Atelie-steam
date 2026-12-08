"""0.9.4 — camada editorial do caderno do construtor: cotas de oficina, pendências por momento,
passos de corte, folhas de traçagem e gabaritos de ângulo. Não altera geometria nem decisões."""
import math, re
from pathlib import Path

MOMENTS = ('antes de comprar', 'antes de cortar', 'antes de usar')
MAX_PENDING_LINES = 15


def fmt_mm(value, step=0.5):
    """Cota de oficina: arredonda a 0,5 mm e usa vírgula decimal (990.523 → '990,5')."""
    v = round(float(value) / step) * step
    if abs(v - round(v)) < 1e-9: return str(int(round(v)))
    return f'{v:.1f}'.replace('.', ',')


def fmt_dims(values):
    return ' × '.join(fmt_mm(x) for x in values)


# ---------------------------------------------------------------- pendências
_BUY = ('material', 'compra', 'aquisição', 'catálogo', 'adesivo', 'fixador', 'ferramenta', 'acessório', 'especificar parafuso', 'parafuso', 'estoque', 'cotação', 'produto')
_USE = ('verificar', 'ensaio', 'estabilidade', 'escorreg', 'abertura', 'carga', 'inspe', 'risco', 'mau uso', 'tomb', 'acabamento', 'farpa', 'aresta', 'peças pequenas', 'conferir vão')


def moment_of(text):
    t = text.casefold()
    if any(k in t for k in ('medir espessura', 'espessura', 'tolerância', 'ajuste', 'reserva', 'medida', 'molde', 'corte', 'cortar', 'bruto', 'densidade')): return 'antes de cortar'
    if any(k in t for k in _BUY): return 'antes de comprar'
    if any(k in t for k in _USE): return 'antes de usar'
    return 'antes de cortar'


def _split(item):
    """'Etapa 04: Especificar parafuso e pré-furo: P01 / P05' → ('Especificar parafuso e pré-furo', 'P01/P05').
    'P03-C01: verificar abertura…' → ('verificar abertura…', 'P03-C01'). 'P01/P02: decisão ausente' idem."""
    m = re.match(r'^Etapa \d+:\s*(.+?):\s*(.+)$', item)
    if m: return m.group(1).strip(), m.group(2).replace(' ', '')
    m = re.match(r'^Etapa \d+:\s*(.+?)\s+([A-Z]+\d+\s*/\s*[A-Z]+\d+)$', item)
    if m: return m.group(1).strip(), m.group(2).replace(' ', '')
    m = re.match(r'^([A-Za-z0-9_-]+(?:\s*/\s*[A-Za-z0-9_-]+)*(?:-[A-Z]\d+)?):\s*(.+)$', item)
    if m and len(m.group(1)) <= 40: return m.group(2).strip(), m.group(1).replace(' ', '')
    m = re.match(r'^(.+?):\s*((?:[A-Za-z0-9_-]+(?:\s*/\s*[A-Za-z0-9_-]+)?(?:,\s*)?)+)$', item)
    if m: return m.group(1).strip(), m.group(2).replace(' ', '')
    return item.strip(), None


SCENARIO_PT = dict(edges_and_points='quinas e pontas', material_finish='acabamento', assembly_operations='montagem',
                   connection_failure='falha de união', tipping_sliding='tombar e escorregar', lateral_racking='balanço lateral',
                   foreseeable_misuse='mau uso previsível', entrapment='aprisionamento', detachable_parts='peças soltáveis', pinching='pinçamento',
                   human_load='carga humana', fall='queda', access_exit='entrada e saída', forward_wheel_stop='roda travada de frente',
                   turn_lateral='curva', edge_support='apoio na borda', front_collision='batida de frente', rear_pull='puxão para trás')


def consolidate_pending(items, limit=MAX_PENDING_LINES):
    """Agrupa pendências repetidas (mesmo texto para várias peças/etapas) e separa por momento.
    Retorna {momento: [linhas]}, total de grupos e quantos ficaram só no anexo."""
    groups = {}
    for raw in items:
        if not isinstance(raw, str) or not raw.strip(): continue
        text, who = _split(raw)
        key = text[0].upper() + text[1:]
        g = groups.setdefault(key, [])
        if who: who = SCENARIO_PT.get(who, who)
        if who and who not in g: g.append(who)
    lines = {m: [] for m in MOMENTS}
    for text, who in groups.items():
        suffix = '' if not who else (f' ({who[0]})' if len(who) == 1 else f' ({len(who)} itens: ' + ', '.join(who[:6]) + (', …' if len(who) > 6 else '') + ')')
        lines[moment_of(text)].append('[ ] ' + text + suffix)
    shown = {m: [] for m in MOMENTS}; budget = limit; hidden = 0
    for m in MOMENTS:
        take = lines[m][:max(0, budget)]; shown[m] = take; budget -= len(take); hidden += len(lines[m]) - len(take)
    return dict(lines=shown, groups=len(groups), hidden=hidden, raw=len(items))


# ---------------------------------------------------------------- corte
CUT_METHODS = ('tico-tico', 'circular', 'bancada', 'serrote', 'serra', 'supplier')


def cut_method(saws, cut_by, tools=()):
    """Escolhe o texto de corte pelas ferramentas reais e por quem corta. Sem serra declarada → madeireira."""
    if cut_by == 'supplier': return 'supplier'
    for s in ('bancada', 'circular', 'tico-tico', 'serrote'):
        if s in saws: return s
    return 'serra' if 'serra' in tools else 'supplier'


_GUIDE = {
    'tico-tico': 'Prenda a régua-guia paralela a cada marca, à distância entre a lâmina e a borda da sapata da sua serra (medir uma vez e anotar). Use lâmina de corte limpo e apoie a chapa dos dois lados do corte.',
    'circular': 'Prenda a régua-guia paralela a cada marca, à distância entre a lâmina e a borda da base da serra circular (medir uma vez e anotar). Regule a profundidade da lâmina conforme o manual da serra e apoie a chapa dos dois lados do corte.',
    'bancada': 'Ajuste a guia paralela da serra de bancada à medida de cada corte e confira com a trena antes de ligar; use empurrador nas peças estreitas.',
    'serra': 'Prenda uma guia reta paralela a cada marca, à distância entre a lâmina e a borda da base da sua serra (medir uma vez e anotar), e apoie a peça dos dois lados do corte.',
    'serrote': 'Prenda uma tira reta de madeira como guia ao longo da marca e serre devagar, conferindo o esquadro. Cortes longos à mão são cansativos: considere pedir à madeireira os cortes mais longos.',
}


STOCK_WORD = dict(sheet='Chapa', board='Tábua', stick='Sarrafo', other='Peça bruta')


def cut_steps(sheet_plan, margin_mm=None, guide_offset_mm=None, method='tico-tico', stock_word='Chapa'):
    """Passos de corte guilhotinado na ordem gerada pelo plano, com texto conforme a ferramenta (ou lista para a
    madeireira). Coordenadas a partir do canto de referência (0,0) do desenho do plano: X para a direita, Y para baixo."""
    if not sheet_plan: return []
    if method not in CUT_METHODS: raise ValueError('método de corte inválido')
    steps = []; n = 0
    for b in sheet_plan.get('boards', []):
        W, H = b['size_mm'][:2]
        if method == 'supplier':
            intro = f"{stock_word} {b['id']} ({fmt_dims([W, H])} mm): leve esta lista à madeireira e peça os cortes nesta ordem; as medidas a partir das bordas já deixam a espessura da lâmina do lado da sobra"
        else:
            intro = f"{stock_word} {b['id']} ({fmt_dims([W, H])} mm): marque o canto de referência (0,0) como no desenho do plano"
        if margin_mm: intro += f"; descartar {fmt_mm(margin_mm)} mm em cada borda de fábrica"
        if method in ('tico-tico', 'circular', 'serra') and guide_offset_mm is not None:
            intro += '. Régua-guia presa com dois grampos, a ' + fmt_mm(guide_offset_mm) + ' mm da marca (distância lâmina–borda da base informada)'
        elif method != 'supplier':
            intro += '. ' + _GUIDE[method].rstrip('.')
        steps.append(dict(board=b['id'], number=None, text=intro + '.'))
        for c in b.get('cuts', []):
            n += 1
            px, py, pw, ph = c['parent']
            if c['axis'] == 'x':
                dist, length, edge = c['at'] - px, ph, 'esquerda'
            else:
                dist, length, edge = c['at'] - py, pw, 'superior'
            text = (f"Corte {n}: no retalho de {fmt_dims([pw, ph])} mm (canto em X {fmt_mm(px)}, Y {fmt_mm(py)}), marque a "
                    f"{fmt_mm(dist)} mm da borda {edge} e serre de ponta a ponta ({fmt_mm(length)} mm).")
            if guide_offset_mm is not None and method in ('tico-tico', 'circular', 'serra'):
                text += f" Régua-guia a {fmt_mm(dist + guide_offset_mm)} mm da mesma borda."
            if method == 'supplier': text = text.replace('marque a', 'corte a').replace(' e serre de ponta a ponta', ', de ponta a ponta')
            steps.append(dict(board=b['id'], number=n, text=text))
    return steps


SHORT_EDGE_MM = 30   # aresta mais curta que isso, em sequência, é aproximação de curva
CURVE_RUN = 4        # quantas arestas curtas seguidas caracterizam um trecho curvo


def _edges(profile):
    return [((x0, y0), (x1, y1), math.hypot(x1 - x0, y1 - y0)) for (x0, y0), (x1, y1) in zip(profile, profile[1:] + profile[:1])]


def curve_edges(profile):
    """Índices das arestas que pertencem a trechos curvos (sequências de arestas curtas, inclusive passando
    pelo fechamento do perfil). Perfis de retas longas não têm trechos curvos."""
    e = _edges(profile); n = len(e); short = [x[2] < SHORT_EDGE_MM for x in e]
    if all(short): return set(range(n))
    out = set(); start = next(i for i in range(n) if not short[i])
    run = []
    for k in range(1, n + 1):
        i = (start + k) % n
        if short[i]: run.append(i)
        else:
            if len(run) >= CURVE_RUN: out.update(run)
            run = []
    return out


def curved_parts(project):
    """Peças com contorno curvo (ou recorte curvo): traçar por molde 1:1, não por pontos."""
    ids = []
    for p in project['parts']:
        if curve_edges(p['profile']) or any(curve_edges(c) for c in (p.get('cutouts') or [])): ids.append(p['id'])
    return ids


def angles_in_project(project, tol=0.25):
    """Ângulos de corte inclinados em arestas retas (≥ 30 mm, fora de trechos curvos), arredondados a 0,5°,
    em graus em relação ao eixo horizontal do perfil. Curvas vão para moldes, não para gabaritos."""
    found = set()
    for p in project['parts']:
        prof = p['profile']; curve = curve_edges(prof)
        for i, ((x0, y0), (x1, y1), length) in enumerate(_edges(prof)):
            if i in curve or length < SHORT_EDGE_MM: continue
            a = math.degrees(math.atan2(abs(y1 - y0), abs(x1 - x0)))
            if min(abs(a), abs(a - 90)) > tol: found.add(round(a * 2) / 2)
    return sorted(found)


def tracing_rows(part):
    """Folha de traçagem: pontos do contorno e recortes cotados a partir da borda esquerda e da base do perfil."""
    xs = [v[0] for v in part['profile']]; ys = [v[1] for v in part['profile']]; x0, y0 = min(xs), min(ys)
    rect = len(part['profile']) == 4 and len(set(xs)) == 2 and len(set(ys)) == 2
    section = part.get('blank') and len(part['blank']) == 3 and abs(part['blank'][2] - part['thickness']) > 1e-6
    curved = bool(curve_edges(part['profile']))
    rows = dict(part=part['id'], name=part['name'], blank=fmt_dims(part['blank']) if part.get('blank') else None,
                outline=None if rect or curved else [f"({fmt_mm(x - x0)}; {fmt_mm(y - y0)})" for x, y in part['profile']],
                curved=curved, cutouts=[], holes=[], section=bool(section),
                template_note=f"Contorno curvo: traçar pelo molde 1:1 (moldes/{part['id']}.pdf), caixa externa {fmt_mm(max(xs) - x0)} × {fmt_mm(max(ys) - y0)} mm." if curved else None)
    for i, c in enumerate(part.get('cutouts') or [], 1):
        cx = [v[0] for v in c]; cy = [v[1] for v in c]
        kind = 'Recorte curvo' if curve_edges(c) else 'Recorte'
        rows['cutouts'].append(f"{kind} {i}: {fmt_mm(max(cx) - min(cx))} × {fmt_mm(max(cy) - min(cy))} mm, canto a {fmt_mm(min(cx) - x0)} mm da esquerda e {fmt_mm(min(cy) - y0)} mm da base" + (' (usar o molde)' if kind == 'Recorte curvo' else ''))
    for i, (hx, hy, r) in enumerate(part.get('holes') or [], 1):
        rows['holes'].append(f"Furo {i}: Ø {fmt_mm(2 * r)} mm, centro a {fmt_mm(hx - x0)} mm da esquerda e {fmt_mm(hy - y0)} mm da base")
    return rows


def export_angle_templates(angles, directory):
    """Gabarito A4 1:1 para regular a sapata ou marcar cortes inclinados: linha de base, linha a θ e a 90−θ,
    escala de conferência de 100 mm."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    directory = Path(directory); directory.mkdir(parents=True, exist_ok=True); files = []
    for a in angles:
        path = directory / f"gabarito-angulo-{str(a).replace('.', '_')}.pdf"; c = canvas.Canvas(str(path), pagesize=A4)
        c.setFont('Helvetica-Bold', 14); c.drawString(20 * mm, 280 * mm, f'Gabarito de ângulo — {str(a).replace(".", ",")}° e {str(90 - a).replace(".", ",")}°')
        c.setFont('Helvetica', 9)
        c.drawString(20 * mm, 273 * mm, 'Imprimir a 100% (sem ajustar à página). Conferir a barra de 100 mm com régua antes de usar.')
        c.drawString(20 * mm, 268 * mm, 'Uso: apoiar a linha de base na borda da peça e transferir a linha inclinada; ou regular a sapata da serra.')
        ox, oy, L = 25 * mm, 60 * mm, 160 * mm
        c.setLineWidth(1.2); c.line(ox, oy, ox + L, oy)
        t = math.radians(a); c.line(ox, oy, ox + L * math.cos(t), oy + L * math.sin(t))
        c.setDash(4, 3); t2 = math.radians(90 - a); c.line(ox, oy, ox + 0.8 * L * math.cos(t2), oy + 0.8 * L * math.sin(t2)); c.setDash()
        c.drawString(ox + L * math.cos(t) - 30 * mm, oy + L * math.sin(t) + 3 * mm, f'{str(a).replace(".", ",")}°')
        c.drawString(ox + 0.8 * L * math.cos(t2) + 2 * mm, oy + 0.8 * L * math.sin(t2), f'{str(90 - a).replace(".", ",")}° (tracejada)')
        c.drawString(ox, oy - 6 * mm, 'linha de base (borda da peça)')
        c.setLineWidth(2); c.line(25 * mm, 30 * mm, 125 * mm, 30 * mm)
        for k in range(11): c.line((25 + 10 * k) * mm, 28 * mm, (25 + 10 * k) * mm, 32 * mm)
        c.drawString(25 * mm, 22 * mm, 'Conferência: 100 mm'); c.showPage(); c.save(); files.append(path.name)
    return files


# ---------------------------------------------------------------- anexo técnico legível
FIELD_PT = dict(purpose='Finalidade', users='Usuários', environment='Ambiente', tools='Ferramentas', experience='Experiência',
                dimensions_mm='Envelope máximo (mm)', use='Uso', use_profile='Perfil de uso', support='Apoio', location='Local',
                budget='Orçamento', deadline='Prazo', ergonomics='Ergonomia', loads='Cargas', sheet='Chapa', stock='Material')
STATUS_PT = dict(confirmed='confirmado', measured='medido', assumption='hipótese', pending='pendente', not_applicable='não se aplica',
                 documented='documentado', proposed='proposto', nominal_to_measure='nominal, a medir')
VALUE_PT = dict(beginner='iniciante', intermediate='intermediária', advanced='avançada', stationary='parado', pushed='empurrado',
                foot_propelled='impulsionado pelos pés', ride_on='montado', inside='dentro', outside='fora', on_top='em cima', none='nenhum',
                ground='chão', structure='estrutura', sheet='chapa', board='tábua', stick='sarrafo', other='outro', self='em casa',
                supplier='pela madeireira', mixed='parte em casa, parte na madeireira')
KEY_PT = dict(occupiable='ocupável', intended_climbing='escalada intencional', human_load='carga humana', child_use='uso infantil',
              ergonomic_fit='ajuste ergonômico', anchored='ancorado', material='material', format_mm='formato (mm)', thickness_mm='espessura (mm)',
              thickness_status='espessura', source='fonte', mode='modo', user_position='posição do usuário', weight_support='peso apoiado em',
              floor='piso', seat='assento', secondary_modes='modos secundários', basis='base', kind='tipo', size_mm='medidas (mm)',
              cut_by='quem corta')
SECTION_PT = dict(mass='Massa e centro de massa', stability='Estabilidade', load_paths='Caminhos de compressão', beams='Flexão',
                  safety='Riscos e aberturas', use_case_coverage='Casos de uso', limitations='Limitações')
KIND_PT = dict(self_weight='peso próprio', intended_use='uso previsto', foreseeable_misuse='mau uso previsível', other='outro')


def plain(value):
    """Valor do brief em português legível, sem sintaxe de dicionário."""
    if isinstance(value, bool): return 'sim' if value else 'não'
    if isinstance(value, dict): return '; '.join(f"{KEY_PT.get(k, k)}: {plain(STATUS_PT.get(v, v) if isinstance(v, str) and k == 'thickness_status' else v)}" for k, v in value.items())
    if isinstance(value, list): return ', '.join(plain(v) for v in value)
    if value is None: return 'não informado'
    if isinstance(value, str) and value in VALUE_PT: return VALUE_PT[value]
    if isinstance(value, float): return f'{value:g}'.replace('.', ',')
    return str(value)


def table(rows, widths=None, font=8):
    from reportlab.platypus import Table, TableStyle, Paragraph
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.colors import HexColor
    from html import escape
    st = ParagraphStyle('cell', fontName='Helvetica', fontSize=font, leading=font + 2)
    head = ParagraphStyle('head', parent=st, fontName='Helvetica-Bold')
    data = [[Paragraph(escape(str(c)), head if i == 0 else st) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), HexColor('#e3ece8')), ('GRID', (0, 0), (-1, -1), 0.3, HexColor('#9fb3ad')),
                           ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 3), ('RIGHTPADDING', (0, 0), (-1, -1), 3)]))
    return t


def num(v, d=1):
    return f'{v:.{d}f}'.replace('.', ',')


def force_diagram(stability, mass, width=440, height=230):
    """Vista lateral esquemática no eixo do sentido mais fraco: chão, base de apoio, contorno do objeto,
    centro de massa e forças críticas no topo. Sem escala de impressão; proporções do CAD."""
    from reportlab.graphics.shapes import Drawing, Line, Rect, Circle, String, PolyLine
    from reportlab.lib.colors import HexColor
    weak = stability['weakest_direction']; k = 0 if 'X' in weak else 1
    hull = stability['support_polygon_mm']; lo = min(v[k] for v in hull); hi = max(v[k] for v in hull)
    z0 = stability['support_plane_z_mm']; pt = stability.get('weakest_point') or stability['critical_forces'][0].get('point')
    rows_pt = [r for r in stability['critical_forces'] if r.get('point', pt) == pt]; top = rows_pt[0]['application_height_mm']
    cg = mass['center_mm'][k]; cgz = mass['center_mm'][2] - z0
    span = max(hi - lo, 1); sc = min((width - 160) / span, (height - 50) / max(top, 1)); ox = 80 - lo * sc; oy = 25
    X = lambda v: ox + v * sc; Z = lambda v: oy + v * sc
    d = Drawing(width, height); ink = HexColor('#193e3c'); wood = HexColor('#e4c69d'); red = HexColor('#a32d2d')
    d.add(Line(20, oy, width - 20, oy, strokeColor=ink, strokeWidth=1))
    d.add(Rect(X(lo), Z(0), (hi - lo) * sc, top * sc, fillColor=wood, strokeColor=ink, strokeWidth=0.6))
    d.add(Line(X(cg), Z(0), X(cg), Z(cgz), strokeColor=ink, strokeDashArray=[3, 2]))
    d.add(Circle(X(cg), Z(cgz), 4, fillColor=ink, strokeColor=ink))
    d.add(String(X(cg) + 10, Z(cgz) - 3, f'centro de massa a {num(cgz, 0)} mm do chão', fontName='Helvetica', fontSize=8, fillColor=ink))
    axis = 'X' if k == 0 else 'Y'
    for r in rows_pt:
        if axis not in r['direction']: continue
        sign = 1 if r['direction'][0] == '+' else -1; x = X(cg); y = Z(top); L = 45
        d.add(Line(x, y, x + sign * L, y, strokeColor=red, strokeWidth=1.4))
        d.add(PolyLine([x + sign * (L - 6), y + 4, x + sign * L, y, x + sign * (L - 6), y - 4], strokeColor=red, strokeWidth=1.4))
        lab = f"{r['direction']}: {num(r['force_N'])} N ({num(r['force_kgf'])} kgf)"
        d.add(String(x + sign * (L + 4) - (len(lab) * 4.1 if sign < 0 else 0), y + 4, lab, fontName='Helvetica', fontSize=8, fillColor=red))
    d.add(String(X(lo), 8, f'base de apoio em {axis}: {num(lo, 0)} a {num(hi, 0)} mm', fontName='Helvetica', fontSize=8, fillColor=ink))
    return d


USE_CASE_PT = dict(forward_wheel_stop='Roda travada de frente (obstáculo, degrau)', turn_lateral='Curva com força lateral',
                   edge_support='Apoio só na borda', front_collision='Batida de frente', rear_pull='Puxão para trás')
USE_CASE_PT.update({k: v[0].upper() + v[1:] for k, v in SCENARIO_PT.items() if k not in USE_CASE_PT})


def _use_case_pt(text):
    key, sep, rest = text.partition(': ')
    return USE_CASE_PT[key] + sep + rest if key in USE_CASE_PT else text


def technical_sections(tech):
    """Lista de itens para o pdf(): títulos em português, tabelas e frases; sem chaves JSON."""
    out = []; H = lambda x: ('HeadX', x); S = lambda x: ('SmallX', x)
    m = tech['mass']; st = tech['stability']
    out.append(H(SECTION_PT['mass']))
    rows = [['Item', 'Massa (kg)', 'Base da massa']] + [[x['part'], num(x['mass_kg'], 2), f"{x['density']['kg_m3']:g} kg/m³ ({STATUS_PT.get(x['density']['status'], x['density']['status'])})"] for x in m['parts']]
    rows += [[x['component'] + ' — ' + x['name'], num(x['mass_kg'], 2), STATUS_PT.get(x['status'], x['status'])] for x in m.get('components', [])]
    rows.append(['Total', num(m['mass_kg'], 2), f"centro de massa X {num(m['center_mm'][0], 0)}, Y {num(m['center_mm'][1], 0)}, Z {num(m['center_mm'][2], 0)} mm"])
    out += [table(rows, [150, 70, 260])]
    if m['assumed_density_parts']: out.append(S('Densidades hipotéticas: pesar uma chapa ou retalho e atualizar antes de concluir.'))
    out.append(H(SECTION_PT['stability']))
    out.append(f"Apoio: {st['support_basis']}. Margem pedida: {num(st['requested_margin_mm'], 0)} mm.")
    if st.get('critical_forces'):
        out.append(force_diagram(st, m))
        out.append(table([['Ponto', 'Altura (mm)', 'Sentido', 'Força (N)', '(kgf)', 'CM à borda (mm)']] + [[r.get('point', 'topo'), num(r['application_height_mm'], 0), r['direction'], num(r['force_N']), num(r['force_kgf'], 2), num(r['distance_to_edge_mm'], 0) + (' (rola antes)' if r.get('rolls_before_tipping') else '')] for r in st['critical_forces']], [90, 60, 50, 70, 50, 90]))
        out.append(f"Sentido mais fraco: {st['weakest_direction']} (ponto: {st.get('weakest_point', 'topo')})." + (' Rodas declaradas: o objeto rola; atrito só vale com trava ou freio.' if st.get('wheels') else '') + f" Centro de massa a {num(st['center_of_mass_height_mm'], 0)} mm do chão; energia potencial {num(st['potential_energy_J'])} J (indicador de consequência, não energia de impacto).")
    out.append(table([['Caso', 'Tipo', 'Força horizontal (N)', 'Margem mínima (mm)', 'Situação']] + [[c['id'], KIND_PT.get(c['kind'], c['kind']), num(math.hypot(*c['resultant_N'][:2])), num(c['min_margin_mm'], 0),
              ('dentro da margem' if c['within_requested_margin'] else 'TOMBA ou fora da margem') + ('' if c.get('slides') is None else ('; escorrega' if c['slides'] else '; não escorrega'))] for c in st['cases']], [90, 90, 90, 90, 120]))
    out += [S(c['id'] + ': ' + c['basis']) for c in st['cases']]
    if st.get('sliding'): out.append(f"Atrito declarado µ = {num(st['sliding']['mu'], 2)} ({st['sliding']['basis']}): escorrega com {num(st['sliding']['force_N'])} N.")
    lp = tech['load_paths']; out.append(H(SECTION_PT['load_paths']))
    out.append(table([['De', 'Para', 'Área (mm²)']] + [[t['from'], t['to'], num(t['area_mm2'], 0)] for t in lp['transfers']], [80, 80, 100]) if lp['transfers'] else 'Nenhuma transferência declarada.')
    out.append('Peças sem caminho demonstrado: ' + (', '.join(lp['parts_without_path']) or 'nenhuma') + '.')
    if tech['beams']:
        out.append(H(SECTION_PT['beams']))
        out.append(table([['Peça', 'Vão (mm)', 'Tensão (MPa)', 'Flecha (mm)', 'Dentro do critério']] + [[b['part'], num(b['span_mm'], 0), num(b['stress_MPa'], 2), num(b['deflection_mm'], 2), 'sim' if b['within_limits'] else 'não'] for b in tech['beams']]))
    sf = tech['safety']; out.append(H(SECTION_PT['safety']))
    if sf.get('risks'): out.append(table([['Risco', 'Situação', 'Controle', 'Verificação']] + [[r['id'], STATUS_PT.get(r['status'], r['status']), r['control'], r['verification']] for r in sf['risks']], [90, 60, 170, 160]))
    if sf.get('openings'):
        groups = {}
        for o in sf['openings']: groups.setdefault(tuple(round(v) for v in o['dimensions_mm']), []).append(o['id'])
        out.append(table([['Abertura (mm)', 'Onde', 'Faixa de atenção (cabeça 89–229 mm)']] + [[' × '.join(map(str, k)), ', '.join(v), 'sim' if any(88.9 < x < 228.6 for x in k) else 'não'] for k, v in groups.items()], [90, 250, 140]))
    uc = tech['use_case_coverage']
    if uc['pending']: out += [H(SECTION_PT['use_case_coverage'])] + [_use_case_pt(x) for x in uc['pending']]
    out += [H(SECTION_PT['limitations'])] + [S(x) for x in tech['limitations'] + st['limitations']]
    return out
