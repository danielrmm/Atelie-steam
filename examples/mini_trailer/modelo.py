"""Exemplo: mini trailer infantil de compensado 10 mm (rev. 2), usado para demonstrar o manual ilustrado 0.9.4.
Eixos: X comprimento (frente=0 -> traseira), Y largura (lateral do balcão em Y=0..10), Z vertical (Z=0 = topo do piso).
Unidades: mm. Todo compensado: resinado 10 mm (chapas 2200 x 1100). Sarrafo 25 x 50.
"""
import json, math, sys

def unit(v):
    n = math.sqrt(sum(c*c for c in v)); return tuple(c/n for c in v)

def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

def boxpart(id, name, x0, x1, y0, y1, z0, z1, note=''):
    """Caixa alinhada aos eixos: perfil no plano XZ, extrudado em +Y (normal (0,1,0) => v=(0,0,-1))."""
    # Com u=(1,0,0) e normal=(0,-1,0): v=(0,0,1), extrusão em -Y a partir de y1.
    return dict(id=id, name=name, profile=[[x0, z0], [x1, z0], [x1, z1], [x0, z1]], thickness=y1-y0,
                origin=[0, y1, 0], u=[1, 0, 0], normal=[0, -1, 0], holes=[], cutouts=[], note=note,
                blank=sorted([round(x1-x0, 1), round(z1-z0, 1), round(y1-y0, 1)], reverse=True))

def rounded_rect(x0, x1, z0, z1, r=40, n=6):
    pts = []
    for cx, cz, a0 in ((x1-r, z0+r, -90), (x1-r, z1-r, 0), (x0+r, z1-r, 90), (x0+r, z0+r, 180)):
        for k in range(n+1):
            a = math.radians(a0 + 90*k/n); pts.append([round(cx + r*math.cos(a), 3), round(cz + r*math.sin(a), 3)])
    return pts


P = dict(
    L=1090, Wi=600, t=10,
    roof=[(0, 330), (230, 750), (680, 750), (1090, 550)],   # quinas do teto (X,Z)
    win_l=(320, 700, 400, 640),      # janela-balcão
    win_r=(420, 670, 420, 620),      # janela de ventilação
    grips=[(90, 210, 200, 240), (920, 1040, 360, 400)],    # alças vazadas (x0,x1,z0,z1)
    skid_x=[50, 532, 1015], skid_out=110, skid_h=50,       # sarrafos transversais da base (posição X da face dianteira)
    counter=(300, 720, 100),
    fake_wheel=(780, 100),           # centro X e raio das rodas decorativas
)

def parts():
    L, Wi, t = P['L'], P['Wi'], P['t']; W = Wi + 2*t
    ps = []
    prof = [[0, -t], [L, -t]] + [[x, z] for x, z in reversed(P['roof'])]
    for id, name, y1, win in (("P01", "Lateral esquerda (balcão)", t, P['win_l']), ("P02", "Lateral direita", W, P['win_r'])):
        cuts = [rounded_rect(*win, r=30)] + [rounded_rect(*g, r=18, n=4) for g in P['grips']]
        ps.append(dict(id=id, name=name, profile=prof, thickness=t, origin=[0, y1, 0], u=[1, 0, 0], normal=[0, -1, 0],
                       holes=[], cutouts=cuts, note="Resinado 10 mm; janela e alças vazadas", blank=[L, 750+t, t]))
    ps.append(boxpart("P03", "Piso", 0, L, t, t+Wi, -t, 0, "Resinado 10 mm"))
    # Teto: 4 placas de 10 mm por fora das bordas das laterais
    segs = [((0, -t), P['roof'][0])] + list(zip(P['roof'][:-1], P['roof'][1:]))
    names = ["Teto 1 – frente", "Teto 2 – frente inclinada", "Teto 3 – topo", "Teto 4 – traseira inclinada"]
    for i, ((x0, z0), (x1, z1)) in enumerate(segs):
        d = unit((x1-x0, 0, z1-z0)); n = unit((-d[2], 0, d[0]))
        if n[2] < -1e-9 or (abs(n[2]) < 1e-9 and n[0] > 0): n = tuple(-c for c in n)
        u = (0.0, 1.0, 0.0); v = (n[1]*u[2]-n[2]*u[1], n[2]*u[0]-n[0]*u[2], n[0]*u[1]-n[1]*u[0])
        ln = math.dist((x0, z0), (x1, z1))
        org = (x0, 0, z0) if abs(v[0]*d[0] + v[2]*d[2] - 1) < 1e-6 else (x1, 0, z1)
        ps.append(dict(id=f"P{4+i:02d}", name=names[i], profile=[[0, 0], [W, 0], [W, ln], [0, ln]], thickness=t,
                       origin=list(org), u=list(u), normal=list(n), holes=[], cutouts=[],
                       note="Resinado 10 mm; colar nas bordas das laterais e parafusar na travessa", blank=[W, round(ln, 1), t]))
    # Cantoneiras do teto: sarrafo 25x50 colado por dentro, rente à borda de cada faceta (8 peças)
    cleat_segs = [((0, 55), (0, 330), 0, 30), (P['roof'][0], P['roof'][1], 30, 30),
                  (P['roof'][1], P['roof'][2], 30, 30), (P['roof'][2], P['roof'][3], 30, 0)]
    k = 0
    for side, org_y in (("esq.", t + 25), ("dir.", W - t)):
        for j, ((x0, z0), (x1, z1), s0, s1) in enumerate(cleat_segs):
            d = unit((x1-x0, 0, z1-z0)); n = unit((-d[2], 0, d[0]))
            if n[2] < -1e-9 or (abs(n[2]) < 1e-9 and n[0] > 0): n = tuple(-c for c in n)
            ni = (-n[0], -n[2]); e = 0.05
            a = (x0 + d[0]*s0 + ni[0]*e, z0 + d[2]*s0 + ni[1]*e); b = (x1 - d[0]*s1 + ni[0]*e, z1 - d[2]*s1 + ni[1]*e)
            pr = [a, b, (b[0]+ni[0]*50, b[1]+ni[1]*50), (a[0]+ni[0]*50, a[1]+ni[1]*50)]
            if sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pr, pr[1:]+pr[:1])) < 0: pr = pr[::-1]
            ln = math.dist(a, b); k += 1
            ps.append(dict(id=f"K{k}", name=f"Cantoneira do teto {j+1} {side}", profile=[[round(x, 3), round(z, 3)] for x, z in pr],
                           thickness=25, origin=[0, org_y, 0], u=[1, 0, 0], normal=[0, -1, 0], holes=[], cutouts=[],
                           note=f"Sarrafo 25x50 x {ln:.0f}; colar e parafusar de fora (3,5x30)", blank=[round(ln), 50, 25]))
    # Cantoneiras internas piso-lateral (sarrafo em pé)
    ps.append(boxpart("C01", "Cantoneira do piso esq.", 0, L, t, t+25, 0, 50, "Sarrafo 25x50 em pé, colado e parafusado no piso"))
    ps.append(boxpart("C02", "Cantoneira do piso dir.", 0, L, W-t-25, W-t, 0, 50, "Sarrafo 25x50 em pé"))
    # Reforço interno sob a janela-balcão e apoio externo do balcão
    x0, x1, z0, z1 = P['win_l']
    ps.append(boxpart("M01", "Reforço interno sob a janela", x0-20, x1+20, t, t+25, z0-50, z0, "Sarrafo 25x50"))
    cx0, cx1, cd = P['counter']
    ps.append(boxpart("B01", "Balcão", cx0, cx1, -cd, 0, z0-t, z0, "Resinado 10 mm; cantos externos R30"))
    ps.append(boxpart("B02", "Apoio do balcão", cx0, cx1, -25, 0, z0-t-50, z0-t, "Sarrafo 25x50; 4x50 de fora até o reforço interno"))
    # Base: 3 sarrafos transversais em pé, salientes 110 mm de cada lado
    for k, sx in enumerate(P['skid_x']):
        ps.append(boxpart(f"S{k+1:02d}", f"Sarrafo da base {k+1}", sx, sx+25, -P['skid_out'], W+P['skid_out'], -t-P['skid_h'], -t,
                          "Sarrafo 25x50 em pé; pontas arredondadas"))
    # Rodas decorativas (discos de 10 mm por fora das laterais)
    fx, fr = P['fake_wheel']
    circ = [[round(fx + fr*math.cos(2*math.pi*k/48), 3), round(-t-P['skid_h']+5+fr + fr*math.sin(2*math.pi*k/48), 3)] for k in range(48)]
    ps.append(dict(id="R01", name="Roda decorativa esq.", profile=circ, thickness=t, origin=[0, 0, 0], u=[1, 0, 0], normal=[0, -1, 0],
                   holes=[], cutouts=[], note="Disco Ø200 da sobra, pintado; 4 parafusos", blank=[200, 200, t]))
    ps.append(dict(id="R02", name="Roda decorativa dir.", profile=circ, thickness=t, origin=[0, W+t, 0], u=[1, 0, 0], normal=[0, -1, 0],
                   holes=[], cutouts=[], note="Disco Ø200 da sobra, pintado; 4 parafusos", blank=[200, 200, t]))
    return ps

if __name__ == '__main__':
    json.dump({"project_id": "MINI-TRAILER-SORVETERIA", "revision": 2, "parts": parts(), "parameters_source": P},
              open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
    print(len(parts()), 'peças')
