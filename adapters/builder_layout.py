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
    m = re.match(r'^([A-Za-z0-9_-]+(?:\s*/\s*[A-Za-z0-9_-]+)*(?:-[A-Z]\d+)?):\s*(.+)$', item)
    if m and len(m.group(1)) <= 40: return m.group(2).strip(), m.group(1).replace(' ', '')
    m = re.match(r'^(.+?):\s*((?:[A-Za-z0-9_-]+(?:\s*/\s*[A-Za-z0-9_-]+)?(?:,\s*)?)+)$', item)
    if m: return m.group(1).strip(), m.group(2).replace(' ', '')
    return item.strip(), None


def consolidate_pending(items, limit=MAX_PENDING_LINES):
    """Agrupa pendências repetidas (mesmo texto para várias peças/etapas) e separa por momento.
    Retorna {momento: [linhas]}, total de grupos e quantos ficaram só no anexo."""
    groups = {}
    for raw in items:
        if not isinstance(raw, str) or not raw.strip(): continue
        text, who = _split(raw)
        key = text[0].upper() + text[1:]
        g = groups.setdefault(key, [])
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
def cut_steps(sheet_plan, margin_mm=None, guide_offset_mm=None):
    """Passos de corte guilhotinado na ordem gerada pelo plano. Coordenadas a partir do canto de referência
    (0,0) do desenho do plano: X para a direita, Y para baixo."""
    if not sheet_plan: return []
    steps = []; n = 0
    for b in sheet_plan.get('boards', []):
        W, H = b['size_mm'][:2]
        intro = f"Chapa {b['id']} ({fmt_dims([W, H])} mm): marque o canto de referência (0,0) como no desenho do plano"
        if margin_mm: intro += f"; descarte {fmt_mm(margin_mm)} mm em cada borda de fábrica"
        intro += ('. Régua-guia presa com dois grampos, a ' + fmt_mm(guide_offset_mm) + ' mm da marca (distância lâmina–borda da sapata informada)' if guide_offset_mm is not None
                  else '. Prenda a régua-guia paralela a cada marca, à distância entre a lâmina e a borda da sapata da sua serra (medir uma vez e anotar)')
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
            if guide_offset_mm is not None:
                text += f" Régua-guia a {fmt_mm(dist + guide_offset_mm)} mm da mesma borda."
            steps.append(dict(board=b['id'], number=n, text=text))
    return steps


def angles_in_project(project, tol=0.25):
    """Ângulos de corte não ortogonais (graus em relação à horizontal do perfil), arredondados a 0,5°."""
    found = set()
    for p in project['parts']:
        prof = p['profile']
        for (x0, y0), (x1, y1) in zip(prof, prof[1:] + prof[:1]):
            a = math.degrees(math.atan2(abs(y1 - y0), abs(x1 - x0)))
            if min(abs(a), abs(a - 90)) > tol: found.add(round(a * 2) / 2)
    return sorted(found)


def tracing_rows(part):
    """Folha de traçagem: pontos do contorno e recortes cotados a partir da borda esquerda e da base do perfil."""
    xs = [v[0] for v in part['profile']]; ys = [v[1] for v in part['profile']]; x0, y0 = min(xs), min(ys)
    rect = len(part['profile']) == 4 and len(set(xs)) == 2 and len(set(ys)) == 2
    section = part.get('blank') and len(part['blank']) == 3 and abs(part['blank'][2] - part['thickness']) > 1e-6
    rows = dict(part=part['id'], name=part['name'], blank=fmt_dims(part['blank']) if part.get('blank') else None,
                outline=None if rect else [f"({fmt_mm(x - x0)}; {fmt_mm(y - y0)})" for x, y in part['profile']],
                cutouts=[], holes=[], section=bool(section))
    for i, c in enumerate(part.get('cutouts') or [], 1):
        cx = [v[0] for v in c]; cy = [v[1] for v in c]
        rows['cutouts'].append(f"Recorte {i}: {fmt_mm(max(cx) - min(cx))} × {fmt_mm(max(cy) - min(cy))} mm, canto a {fmt_mm(min(cx) - x0)} mm da esquerda e {fmt_mm(min(cy) - y0)} mm da base")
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
                budget='Orçamento', deadline='Prazo', ergonomics='Ergonomia', loads='Cargas', sheet='Chapa')
STATUS_PT = dict(confirmed='confirmado', measured='medido', assumption='hipótese', pending='pendente', not_applicable='não se aplica',
                 documented='documentado', proposed='proposto', nominal_to_measure='nominal, a medir')
VALUE_PT = dict(beginner='iniciante', intermediate='intermediária', advanced='avançada', stationary='parado', pushed='empurrado',
                foot_propelled='impulsionado pelos pés', ride_on='montado', inside='dentro', outside='fora', on_top='em cima', none='nenhum',
                ground='chão', structure='estrutura')
KEY_PT = dict(occupiable='ocupável', intended_climbing='escalada intencional', human_load='carga humana', child_use='uso infantil',
              ergonomic_fit='ajuste ergonômico', anchored='ancorado', material='material', format_mm='formato (mm)', thickness_mm='espessura (mm)',
              thickness_status='espessura', source='fonte', mode='modo', user_position='posição do usuário', weight_support='peso apoiado em',
              floor='piso', seat='assento', secondary_modes='modos secundários', basis='base')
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
    z0 = stability['support_plane_z_mm']; top = stability['critical_forces'][0]['application_height_mm']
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
    for r in stability['critical_forces']:
        if axis not in r['direction']: continue
        sign = 1 if r['direction'][0] == '+' else -1; x = X(cg); y = Z(top); L = 45
        d.add(Line(x, y, x + sign * L, y, strokeColor=red, strokeWidth=1.4))
        d.add(PolyLine([x + sign * (L - 6), y + 4, x + sign * L, y, x + sign * (L - 6), y - 4], strokeColor=red, strokeWidth=1.4))
        lab = f"{r['direction']}: {num(r['force_N'])} N ({num(r['force_kgf'])} kgf)"
        d.add(String(x + sign * (L + 4) - (len(lab) * 4.1 if sign < 0 else 0), y + 4, lab, fontName='Helvetica', fontSize=8, fillColor=red))
    d.add(String(X(lo), 8, f'base de apoio em {axis}: {num(lo, 0)} a {num(hi, 0)} mm', fontName='Helvetica', fontSize=8, fillColor=ink))
    return d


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
        out.append(table([['Sentido', 'Força no topo (N)', '(kgf)', 'Distância do CM à borda (mm)']] + [[r['direction'], num(r['force_N']), num(r['force_kgf'], 2), num(r['distance_to_edge_mm'], 0)] for r in st['critical_forces']], [70, 110, 60, 180]))
        out.append(f"Sentido mais fraco: {st['weakest_direction']}. Centro de massa a {num(st['center_of_mass_height_mm'], 0)} mm do chão; energia potencial {num(st['potential_energy_J'])} J (indicador de consequência, não energia de impacto).")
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
    if uc['pending']: out += [H(SECTION_PT['use_case_coverage'])] + uc['pending']
    out += [H(SECTION_PT['limitations'])] + [S(x) for x in tech['limitations'] + st['limitations']]
    return out
