"""Exemplo 0.9.4: manual ilustrado (estilo LEGO) do mini trailer, gerado só pelo módulo illustrated_manual.

Uso: python examples/mini_trailer/manual_demo.py SAIDA
Projeto fictício de exemplo; sem dados pessoais. Não libera fabricação.
"""
import sys, math, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT/'adapters')]
from modelo import parts, P, unit, rounded_rect
from project_cli import create_project
from fabrication import plan_cut
from illustrated_manual import export_illustrated_manual, export_scene, estimate_paint, cut_sequence, draw_cut_sheet, ergonomics

t = 10; W = 620; G = -60
PR = {p['id']: p for p in parts()}

# ---------------------------------------------------------------- geometria auxiliar (parafusos e faixas)
def line(a, b, d, L, spacing=150, end=40): return dict(line={'from': list(a), 'to': list(b), 'spacing': spacing, 'end_margin': end}, dir=list(d), length=L, diameter=3.5)
def k_segs():
    segs = [((0, 55), (0, 330), 0, 30), (P['roof'][0], P['roof'][1], 30, 30), (P['roof'][1], P['roof'][2], 30, 30), (P['roof'][2], P['roof'][3], 30, 0)]; out = []
    for (x0, z0), (x1, z1), s0, s1 in segs:
        d = unit((x1-x0, z1-z0)); n = (-d[1], d[0])
        if n[1] < -1e-9 or (abs(n[1]) < 1e-9 and n[0] > 0): n = (-n[0], -n[1])
        a = (x0 + d[0]*s0 - n[0]*25, z0 + d[1]*s0 - n[1]*25); b = (x1 - d[0]*s1 - n[0]*25, z1 - d[1]*s1 - n[1]*25); out.append((a, b, n))
    return out
KS = k_segs()
def sc_k(side): return [line((a[0], 0 if side == 'L' else W, a[1]), (b[0], 0 if side == 'L' else W, b[1]), (0, 1 if side == 'L' else -1, 0), 30) for a, b, n in KS]
def sc_plate(i):
    segs = [((0, -t), P['roof'][0])] + list(zip(P['roof'][:-1], P['roof'][1:])); (x0, z0), (x1, z1) = segs[i]
    d = unit((x1-x0, z1-z0)); n = (-d[1], d[0])
    if n[1] < -1e-9 or (abs(n[1]) < 1e-9 and n[0] > 0): n = (-n[0], -n[1])
    out = []
    for y in (22, W-22):
        if i == 0:
            out += [dict(start=[-t, y, 25], dir=[1, 0, 0], length=30, diameter=3.5), line((-t, y, 85), (-t, y, 290), (1, 0, 0), 30, end=0)]
        else:
            a, b, _ = KS[i]; pa = (a[0] + n[0]*(25 + t), a[1] + n[1]*(25 + t)); pb = (b[0] + n[0]*(25 + t), b[1] + n[1]*(25 + t))
            out.append(line((pa[0], y, pa[1]), (pb[0], y, pb[1]), (-n[0], 0, -n[1]), 30, end=20))
    return out
def kfoot(i, side): q = PR[f'K{i}']; return dict(profile=q['profile'], thickness=1.2, origin=[0, t + 1.2, 0] if side == 'L' else [0, W - t, 0], u=[1, 0, 0], normal=[0, -1, 0])
def facet_glue(i):
    segs = [((0, -t), P['roof'][0])] + list(zip(P['roof'][:-1], P['roof'][1:])); (x0, z0), (x1, z1) = segs[i]
    d = unit((x1-x0, z1-z0)); n = (-d[1], d[0])
    if n[1] < -1e-9 or (abs(n[1]) < 1e-9 and n[0] > 0): n = (-n[0], -n[1])
    pr = [(x0, z0), (x1, z1), (x1+n[0]*1.2, z1+n[1]*1.2), (x0+n[0]*1.2, z0+n[1]*1.2)]
    if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pr, pr[1:]+pr[:1])) < 0: pr = pr[::-1]
    return [dict(profile=[list(p) for p in pr], thickness=35, origin=[0, oy, 0], u=[1, 0, 0], normal=[0, -1, 0]) for oy in (35, W)]
def center(pid):
    pr = PR[pid]; from shapely.geometry import Polygon
    c = Polygon(pr['profile']).centroid; y = pr['origin'][1] - pr['thickness']/2
    if pr['normal'] == [0, -1, 0] and pr['u'] == [1, 0, 0]: return [c.x, y, c.y]
    return None

KL = ['K1', 'K2', 'K3', 'K4']; KR = ['K5', 'K6', 'K7', 'K8']; GAB = dict(box=[470, 500, t, W-t, 640, 660], color='#1D9E75')
SZ = {'P01': 'ret. 1090 × 760', 'P02': 'ret. 1090 × 760', 'P03': '1090 × 600', 'P04': '620 × 340', 'P05': '620 × 479', 'P06': '620 × 450', 'P07': '620 × 456',
      'B01': '420 × 100', 'R01': 'Ø200', 'R02': 'Ø200', 'K1': '245', 'K5': '245', 'K2': '419', 'K6': '419', 'K3': '390', 'K7': '390', 'K4': '426', 'K8': '426',
      'C01': '1090', 'C02': '1090', 'S01': '840', 'S02': '840', 'S03': '840', 'M01': '420', 'B02': '420'}
ORIG = {**{k: 'chapa A' for k in ('P01', 'P02', 'B01', 'R01', 'R02')}, **{k: 'chapa B' for k in ('P03', 'P04', 'P05', 'P06', 'P07')},
        **{k: 'sarrafo 1' for k in ('C01', 'C02', 'M01', 'K5')}, **{k: 'sarrafo 2' for k in ('S01', 'S02', 'S03', 'K1')},
        **{k: 'sarrafo 3' for k in ('K4', 'K8', 'B02', 'K2', 'K6', 'K3', 'K7')}}
NAMES = {**{k: 'Sarrafo de apoio do teto' for k in KL + KR}, 'C01': 'Sarrafo do piso', 'C02': 'Sarrafo do piso'}
COLORS = {'menta': '#94D6C4', 'coral': '#F5877A', 'creme': '#FAF2DB', 'preto': '#222222', 'mostarda': '#EDB838', 'branco': '#F8F8F8'}
PAINT = {**{k: COLORS['menta'] for k in ('P01', 'P02')}, 'P04': COLORS['coral'], 'B02': COLORS['coral'], **{k: COLORS['creme'] for k in ('P03', 'P05', 'P06', 'P07', 'B01', 'M01')},
         'R01': COLORS['preto'], 'R02': COLORS['preto'], **{k: COLORS['mostarda'] for k in ('S01', 'S02', 'S03')}}

def step(title, add, views, items, kid, check, tools='', legend=('nova', 'cola', 'parafuso'), **kw):
    return dict(title=title, group='CONSTRUIR', add=add, views=views, items=items, kid=kid, check=check, tools=tools, legend=list(legend), **kw)

def build(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    project = create_project('MINI-TRAILER-EXEMPLO', parts=parts())
    # 1. cena em escala e ergonomia
    band = dict(profile=[[0, -t], [1090, -t], [1090, 340], [0, 340]], thickness=1, origin=[0, 0, 0], normal=[0, -1, 0], cutouts=[rounded_rect(*P['grips'][0], r=18, n=4)], color=COLORS['coral'])
    band_r = dict(band, origin=[0, W + 1, 0]); erg = ergonomics(1200)
    pronto = export_scene(project, dict(colors=PAINT, decals=[band, band_r], people=[dict(pose='em_pe', x=-520, y=-260, ground=G, heading=-75)], camera=(-.45, -1.35, .35),
                                         ground=(-750, -500, 1250, 800, G-1), dims=[[[1150, -110, G], [1150, -110, 760], '820'], [[0, -330, G], [1090, -330, G], '1090'], [[-700, -260, G], [-700, -260, 1140], '1200']]), out, 'pronto')
    corte = export_scene(project, dict(colors=PAINT, decals=[band, band_r], clip=dict(origin=[560, 0, 0], normal=[1, 0, 0]), camera=(-1, -.12, .08),
                                        people=[dict(pose='sentada', x=640, y=330, heading=-90), dict(pose='ajoelhada', x=640, y=-270, ground=G, heading=90)],
                                        dims=[[[560, 470, 0], [560, 470, 750], '750 interno'], [[560, -150, G], [560, -150, 400], '460 do chão'], [[560, 330, 0], [560, 330, erg['approx_mm']['altura_sentada']], str(erg['approx_mm']['altura_sentada'])]]), out, 'corte')
    # 2. madeireira: plano de corte da revisão + ordem numerada
    inv = dict(schema_version='1.0', revision=1, units='mm', tools=[], stock=[dict(id=f'CHAPA-{c}', width=2200, height=1100, thickness=10, grain='none', status='usable', material='resinado', note='') for c in 'AB'])
    sheet_ids = [k for k, v in ORIG.items() if v.startswith('chapa')]
    sub = create_project('MINI-TRAILER-CHAPAS', parts=[PR[k] for k in sheet_ids])
    plan = plan_cut(sub, inv, {k: dict(material='resinado', grain='none', rotate=True) for k in sheet_ids}, kerf=3, margin=0)
    seq = cut_sequence(plan); cut_png = draw_cut_sheet(seq, out/'madeireira.png', NAMES)
    # 3. pintura por área
    paint = estimate_paint(project, {**{k: dict(face_a='menta', face_b='creme', edges='menta') for k in ('P01', 'P02')}, 'P04': dict(face_a='coral', face_b='creme', edges='coral'),
                                     **{k: dict(face_a='creme', face_b='creme', edges='creme') for k in ('P05', 'P06', 'P07', 'B01')}, 'P03': dict(face_a='creme'),
                                     'bands': [dict(part='P01', face='face_a', polygon=band['profile'], color='coral'), dict(part='P02', face='face_a', polygon=band['profile'], color='coral')]},
                           coats={'creme': 1})
    # 4. etapas
    cur = []
    steps = [{'section': [3, 'Construir', 'Montagem da caixa e do teto. Cada passo: peças, imagem, ações numeradas, tarefa da criança e conferência.']},
        step('Sarrafos de apoio do teto: lateral esquerda', ['P01'] + KL,
             [dict(move={k: [0, 130, 0] for k in KL}, glue=[kfoot(i, 'L') for i in range(1, 5)], camera=(.25, 1, .55), zoom=1.12, front='R', caption='Peça deitada, face DENTRO para cima',
                   labels=KL, marks=[[1, [120, t, 300]], [2, [455, t + 130, 760]]], dims=[[[0, t, -t], [0, t, 55], '65']]),
              dict(screws=sc_k('L'), camera=(.25, -1, .55), zoom=1.12, xray=['P01'], labels=[], marks=[[3, [455, 0, 700]]], front='L', caption='Virada: parafusos por fora')],
             [(1, 'Marque 30 mm de cada lado das quinas e 65 mm até a ponta do K1.'), (2, 'Cola na faixa amarela; sarrafos rentes à borda; 2 grampos.'), (3, 'Vire; linha a 25 mm da borda; parafuso a cada 150 mm.')],
             'Conferir com o dedo que não há degrau.', 'Régua passa lisa sobre lateral e sarrafo.', 'cola, 2 grampos, broca 3 mm, escareador'),
        step('Sarrafos de apoio do teto: lateral direita', ['P02'] + KR,
             [dict(move={k: [0, -130, 0] for k in KR}, glue=[kfoot(i, 'R') for i in range(1, 5)], camera=(.25, -1, .55), zoom=1.12, front='L', labels=KR, marks=[[1, [120, W-t, 300]], [2, [455, W-t-130, 760]]]),
              dict(screws=sc_k('R'), camera=(.25, 1, .55), zoom=1.12, xray=['P02'], labels=[], marks=[[3, [455, W, 700]]], front='R')],
             [(1, 'Mesmas marcas da esquerda.'), (2, 'Cola e K5 a K8 na face DENTRO (espelhada).'), (3, 'Parafuse por fora a cada 150 mm.')],
             'Conferir o degrau com o dedo.', 'Face DENTRO com face DENTRO: sarrafos de frente uns para os outros.', 'cola, 2 grampos, broca 3 mm'),
        step('Sarrafos do piso', ['P03', 'C01', 'C02'],
             [dict(subassembly=['P03'], move={'C01': [0, 0, 140], 'C02': [0, 0, 140]}, glue=[dict(box=[0, 1090, t, t+25, 0, 1.2]), dict(box=[0, 1090, W-t-25, W-t, 0, 1.2])], camera=(-1, -1.3, 1.1),
                   labels=['C01', 'C02'], marks=[[1, [150, 22, 0]], [2, [650, 22, 190]]], dims=[[[0, -40, 0], [1090, -40, 0], '1090']], front='L'),
              dict(subassembly=['P03'], screws=[line((0, y, -t), (1090, y, -t), (0, 0, 1), 30, end=30) for y in (22.5, W-22.5)], camera=(-.9, -1.3, -.75), labels=[], marks=[[3, [500, 22, -t]]], front='L', caption='Piso virado')],
             [(1, 'Cola nas faixas de 25 mm sem tinta.'), (2, 'C01 e C02 em pé, rentes à borda.'), (3, 'Vire; linha a 12,5 mm da borda; a cada 150 mm.')],
             'Espalhar a cola com pincel.', 'Sarrafos em pé e alinhados com a borda.', 'cola, 2 grampos, broca 3 mm'),
        step('Pés da base', ['S01', 'S02', 'S03'],
             [dict(subassembly=['P03', 'C01', 'C02'], screws=[dict(start=[sx+12.5, y, 0], dir=[0, 0, -1], length=50, diameter=4) for sx in P['skid_x'] for y in (85, 235, 385, 535)], camera=(-1, -1.35, 1.1), front='L',
                   labels=['S01', 'S02', 'S03'], marks=[[1, [544, 85, 0]]], dims=[[[0, -110, G], [532, -110, G], '532'], [[1027, -110, -t], [1027, t, -t], '120']])],
             [(1, 'Pés a 50, 532 e 1015 mm da frente; sem cola; 4 parafusos por pé, a 75, 225, 375 e 525 mm da borda do piso.')],
             'Segurar a trena e ler as medidas.', 'Diagonais do piso iguais (até 2 mm).', 'esquadro, trena, broca 3 mm', legend=('nova', 'parafuso')),
        step('Laterais na base e gabarito', [],
             [dict(glue=[dict(box=[0, 1090, t-1.2, t, 0, 50]), dict(box=[0, 1090, W-t, W-t+1.2, 0, 50])], extras=[GAB], camera=(-1, -1.1, 1.0), front='L',
                   screws=[line((0, y, 25), (1090, y, 25), (0, 1 if y == 0 else -1, 0), 30) for y in (0, W)], labels=[['gabarito 600', [485, W/2, 660]]],
                   marks=[[1, [300, t, 25]], [2, [520, W/2, 700]]], dims=[[[440, t, 640], [440, W-t, 640], '600']])],
             [(1, 'Cola nos sarrafos do piso; laterais encostadas; parafusos por fora a 35 mm da borda de baixo, a cada 150 mm.'), (2, 'Gabarito de 600 entre as laterais, logo abaixo dos sarrafos do topo.')],
             'Ajudar a segurar a lateral, com o adulto.', 'Largura interna em cima igual à de baixo: 600 mm.', 'cola, 2 grampos, esquadro, broca 3 mm', legend=('cola', 'parafuso', 'gabarito')),
    ]
    steps.append(step('Reforço e balcão', ['M01', 'B02', 'B01'],
             [dict(move={'M01': [0, 150, 0], 'B02': [0, -110, 0], 'B01': [0, -110, 120]}, xray=['P01'], glue=[dict(box=[300, 720, t, t+1.2, 350, 400]), dict(box=[300, 720, -1.2, 0, 340, 390])],
                   arrows=[[[510, 260, 375], [510, 60, 375]], [[510, -230, 365], [510, -50, 365]]], camera=(-.35, -1.4, .5), zoom=1.45, focal=[510, 0, 330], labels=['M01', 'B02', 'B01'],
                   marks=[[1, [720, 35, 400]], [2, [300, -25, 365]], [3, [510, -110, 520]]], caption='Lateral transparente para ver o reforço'),
              dict(screws=[dict(start=[x, 0, 375], dir=[0, 1, 0], length=30, diameter=3.5) for x in (330, 510, 690)] + [dict(start=[x, -25, 370], dir=[0, 1, 0], length=50, diameter=4) for x in (320, 415, 510, 605, 700)]
                   + [dict(start=[x, -12, 400], dir=[0, 0, -1], length=30, diameter=3.5) for x in (320, 415, 510, 605, 700)], xray=['P01'], camera=(-.35, -1.4, .5), zoom=1.45, focal=[510, 0, 330], labels=[],
                   dims=[[[260, -100, 0], [260, -100, 400], '400']])],
             [(1, 'M01 por dentro, rente ao peitoril; 3 parafusos de fora.'), (2, 'B02 por fora; 4 × 50 a cada 100 mm, 30 mm abaixo do peitoril.'), (3, 'Balcão B01 colado e parafusado de cima, a 12 mm da lateral.')],
             'Lixar os cantos do balcão.', 'Balcão nivelado, 400 mm acima do piso.', 'cola, 2 grampos, broca 3 mm'))
    roof = ['P04', 'P05', 'P06', 'P07']; desc = ['Teto 1: frente', 'Teto 2: frente inclinada', 'Teto 3: topo', 'Teto 4: traseira']
    for i, pid in enumerate(roof):
        v = dict(screws=sc_plate(i), glue=facet_glue(i), extras=[GAB] if i < 3 else [], camera=(-1, -1.1, 1.25) if i else (-1.3, -.8, .6), labels=[pid], front='L')
        steps.append(step(desc[i], [pid], [v], ['Cola nas faixas de 35 mm; bordas rentes à face de fora; parafusos a 22 mm da borda, a cada 150 mm.'],
                          'Passar a cola nas faixas.', 'Nenhuma cabeça saliente; placa não range.', 'cola, broca 3 mm, escareador', legend=('nova', 'cola', 'parafuso', 'gabarito') if i < 3 else ('nova', 'cola', 'parafuso')))
    steps.append(step('Rodas decorativas', ['R01', 'R02'], [dict(move={'R01': [0, -170, 0]}, arrows=[[[780, -170, 45], [780, -25, 45]]], labels=['R01'], marks=[[1, [735, -t, 25]]],
                                                                    dims=[[[0, -t, G], [780, -t, G], '780']], front='L',
                                                                    screws=[dict(start=[x, y, 25], dir=[0, d, 0], length=30, diameter=3.5) for x in (735, 825) for y, d in ((-t, 1), (W + t, -1))])],
                      [(1, 'Centro a 780 mm da frente; 2 parafusos a 35 mm da borda de baixo da lateral, entrando no sarrafo do piso.')],
                      'Escolher as cores das rodas.', 'As duas rodas na mesma altura.', 'cola, broca 3 mm', legend=('nova', 'parafuso')))
    paint_items = [f"{c['color']}: {c['area_m2']} m², {c['coats']} demão(s), cerca de {c['ml']} ml (lata de {c['can_ml']} ml)" for c in paint['colors']]
    spec = dict(title='Mini trailer (exemplo)', origins=ORIG, sizes=SZ, names=NAMES, colors={k: '#EDCC8C' for k in ORIG if ORIG[k].startswith('sarrafo')},
                pages_before=[dict(group='PARTE 1 · O PROJETO', title='O trailer pronto', images=[dict(path=pronto['image'], anchors=pronto['anchors'], caption='Boneco: proporções médias de uma criança de 1,20 m')],
                                   facts=[('Por fora', '1100 × 840 × 820'), ('Por dentro', '1090 × 600 × 750'), ('Balcão', '400 acima do piso, 460 do chão')]),
                              dict(group='PARTE 1 · O PROJETO', title='Como a criança usa', images=[dict(path=corte['image'], anchors=corte['anchors'], caption='Corte na altura da janela')],
                                   items=[f"Sentada, a cabeça fica perto de {erg['approx_mm']['altura_sentada']} mm; ajoelhada, cerca de {erg['approx_mm']['ajoelhada']} mm: dentro, só sentada.",
                                          'Valores aproximados: confira com o teste de alturas antes de comprar.']),
                              dict(group='PARTE 2 · COMPRAS', title='Folha para a madeireira', images=[dict(path=cut_png, height=1100)],
                                   items=['Cortes na ordem dos números (heurística guilhotinada de plan_cut; confirme com o operador).', 'Escreva o código a lápis em cada peça.'],
                                   check='Volte com todas as peças de chapa identificadas.'),
                              dict(group='PARTE 4 · PINTAR', title='Tinta por cor (estimativa)', items=paint_items + ['Rendimento de 10 m²/L por demão, com 15% de perda: confira na lata.'])],
                steps=steps)
    r = export_illustrated_manual(project, spec, out)
    (out/'resumo.json').write_text(json.dumps(dict(manual=r, paint=paint, cuts=[len(b['cuts']) for b in seq['boards']], unplaced=plan['unplaced']), ensure_ascii=False, indent=2))
    return r

if __name__ == '__main__':
    r = build(sys.argv[1] if len(sys.argv) > 1 else 'saida-mini-trailer'); print(json.dumps({k: r[k] for k in ('pdf', 'pages', 'steps', 'screws', 'screw_issues', 'warnings')}, ensure_ascii=False, indent=1))
