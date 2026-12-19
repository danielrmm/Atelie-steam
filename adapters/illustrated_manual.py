"""Manual ilustrado 0.9.4 (estilo LEGO): compra, madeireira e montagem com a criança.

Derivado da geometria CAD da revisão: vistas "encaixar" (peça afastada, seta, cola) e
"fixar" (parafusos), âncoras projetadas para etiquetas, números e cotas, miniaturas de
peças, cena em escala com boneco de criança, estimativa de pintura por área, ordem de
cortes numerada a partir de `plan_cut` e lista de compras por loja.
Não aprova fabricação, não mede resistência e não substitui ensaio físico.
"""
from pathlib import Path
import json, math, copy, re, tempfile, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops
from connections import fingerprint

STATUS = 'preliminar — manual ilustrado; não libera fabricação nem uso'
PLY = (0.86, 0.83, 0.77); WOOD = (0.93, 0.80, 0.55); NEW = (0.98, 0.50, 0.12)
GLUE = (1.0, 0.86, 0.10); TAPE = (0.25, 0.55, 0.95); SCREW = (0.85, 0.10, 0.10); MANNEQUIN = (0.63, 0.69, 0.79)

# ----------------------------------------------------------------------------- utilidades
def _num(x, lo=-1e5, hi=1e5):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or not lo <= x <= hi: raise ValueError('número inválido')
    return float(x)
def _vec(v, n=3):
    if not isinstance(v, (list, tuple)) or len(v) != n: raise ValueError('vetor inválido')
    return [_num(x) for x in v]
def _unit(v):
    a = np.asarray(_vec(v), float); L = np.linalg.norm(a)
    if L < 1e-9: raise ValueError('direção nula')
    return a / L
def _text(s, limit=600):
    if not isinstance(s, str) or not s.strip() or len(s) > limit: raise ValueError('texto inválido ou excessivo')
    return s.strip()
def _hex(c):
    if isinstance(c, str) and re.fullmatch(r'#[0-9A-Fa-f]{6}', c): return tuple(int(c[i:i+2], 16)/255 for i in (1, 3, 5))
    if isinstance(c, (list, tuple)) and len(c) == 3: return tuple(_num(x, 0, 1) for x in c)
    raise ValueError('cor inválida')
def _font(size, bold=False):
    for name in (('DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if bold else ('DejaVuSans.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')):
        try: return ImageFont.truetype(name, size)
        except OSError: continue
    return ImageFont.load_default()

def expand_screws(specs):
    """Parafusos explícitos ou linhas: {'line':{'from','to','spacing','end_margin','min'},'dir','length','diameter'}."""
    out = []
    for s in specs or []:
        if not isinstance(s, dict): raise ValueError('parafuso inválido')
        d = _unit(s['dir']); L = _num(s['length'], 1, 300); dia = _num(s.get('diameter', 3.5), 1, 20)
        if 'line' in s:
            ln = s['line']; a = np.asarray(_vec(ln['from'])); b = np.asarray(_vec(ln['to'])); span = float(np.linalg.norm(b - a))
            sp = _num(ln.get('spacing', 150), 20, 2000); em = _num(ln.get('end_margin', 40), 0, 2000); mn = int(ln.get('min', 2))
            if span < 2*em: raise ValueError('linha de parafusos menor que as margens')
            n = max(mn, math.ceil((span - 2*em)/sp) + 1)
            pts = [a + (b - a)*((em + (span - 2*em)*k/(n - 1))/span) for k in range(n)] if n > 1 else [(a + b)/2]
        else: pts = [np.asarray(_vec(s['start']))]
        out += [dict(start=[float(x) for x in p], dir=d.tolist(), length=L, diameter=dia) for p in pts]
    return out

def _screw_key(s): return f"{s['diameter']:g} × {s['length']:g}".replace('.', ',')

def export_scene(project, scene, root, name):
    if not re.fullmatch(r'[a-z0-9-]{1,40}', name or ''): raise ValueError('nome de cena inválido')
    root = Path(root); root.mkdir(parents=True, exist_ok=True); out = root/f"{project['project_id']}-R{project['revision']:03d}-cena-{name}.png"
    if out.exists(): raise FileExistsError('cena já exportada')
    return render_scene(project, scene, out)

def check_screws(project, screws):
    """Cada parafuso precisa começar numa superfície e terminar dentro de madeira (sem ponta exposta)."""
    from project_cli import check
    import cadquery as cq
    shapes = [s for s, _ in check(project)]; issues = []
    def inside(p): return any(s.isInside(cq.Vector(*p), 0.05) for s in shapes)
    for i, s in enumerate(screws):
        a = np.asarray(s['start']); d = np.asarray(s['dir']); tip = a + d*(s['length'] - 0.5)
        if not inside(tip): issues.append(dict(index=i, start=s['start'], problem='ponta fora da madeira (atravessa ou fica no ar)'))
        elif not inside(a + d*1.0): issues.append(dict(index=i, start=s['start'], problem='cabeça não começa na superfície'))
    return issues

# ----------------------------------------------------------------------------- VTK
def _polydata(v, f):
    import vtk
    from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
    pts = vtk.vtkPoints(); pts.SetData(numpy_to_vtk(np.ascontiguousarray(v, dtype=np.float64), deep=True))
    cells = vtk.vtkCellArray(); tri = np.ascontiguousarray(np.column_stack([np.full(len(f), 3), f]).ravel(), dtype=np.int64)
    cells.ImportLegacyFormat(numpy_to_vtkIdTypeArray(tri, deep=True)); pd = vtk.vtkPolyData(); pd.SetPoints(pts); pd.SetPolys(cells); return pd

def _strip_pd(spec):
    """Faixa fina (cola, fita, decalque): {'box':[x0,x1,y0,y1,z0,z1]} ou painel {'profile','thickness','origin','u','normal','cutouts'}."""
    import vtk
    if 'box' in spec:
        b = _vec(spec['box'], 6); c = vtk.vtkCubeSource(); c.SetBounds(*b); c.Update(); return c.GetOutput()
    from paineis_livres import build
    s, _ = build(dict(id='x', name='x', profile=spec['profile'], thickness=_num(spec['thickness'], .1, 500), origin=_vec(spec['origin']),
                      u=_vec(spec.get('u', [1, 0, 0])), normal=_vec(spec.get('normal', [0, 0, 1])), holes=[], cutouts=spec.get('cutouts', [])))
    vs, fs = s.tessellate(.2, .2); return _polydata(np.array([x.toTuple() for x in vs]), np.asarray(fs, dtype=np.int64))

def _actor(pd, color, opacity=1.0, edges=True, pos=(0, 0, 0), clip=None):
    import vtk
    nm = vtk.vtkPolyDataNormals(); nm.SetInputData(pd); nm.SetFeatureAngle(30); nm.SplittingOn()
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(nm.GetOutputPort()); a = vtk.vtkActor(); a.SetMapper(m); a.SetPosition(*pos)
    p = a.GetProperty(); p.SetColor(*color); p.SetAmbient(.35); p.SetDiffuse(.7); p.SetOpacity(opacity)
    if clip is not None:
        pl = vtk.vtkPlane(); pl.SetOrigin(*clip['origin']); pl.SetNormal(*clip['normal']); m.AddClippingPlane(pl)
    acts = [a]
    if edges and opacity > .3:
        fe = vtk.vtkFeatureEdges(); fe.SetInputData(pd); fe.BoundaryEdgesOn(); fe.FeatureEdgesOn(); fe.SetFeatureAngle(30); fe.ManifoldEdgesOff(); fe.NonManifoldEdgesOff()
        em = vtk.vtkPolyDataMapper(); em.SetInputConnection(fe.GetOutputPort()); em.ScalarVisibilityOff()
        if clip is not None:
            pl2 = vtk.vtkPlane(); pl2.SetOrigin(*clip['origin']); pl2.SetNormal(*clip['normal']); em.AddClippingPlane(pl2)
        e = vtk.vtkActor(); e.SetMapper(em); e.SetPosition(*pos); e.GetProperty().SetColor(.15, .15, .15); e.GetProperty().SetLineWidth(1.6)
        if opacity < 1: e.GetProperty().SetOpacity(opacity)
        acts.append(e)
    return acts

def _oriented(source, p0, d, scale):
    import vtk
    tf = vtk.vtkTransform(); tf.Translate(*p0); x = np.array([1., 0, 0]); ax = np.cross(x, d); ang = math.degrees(math.acos(max(-1, min(1, float(x @ d)))))
    if np.linalg.norm(ax) > 1e-9: tf.RotateWXYZ(ang, *ax)
    elif ang > 90: tf.RotateWXYZ(180, 0, 0, 1)
    tf.Scale(*scale); f = vtk.vtkTransformPolyDataFilter(); f.SetInputConnection(source.GetOutputPort()); f.SetTransform(tf)
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(f.GetOutputPort()); a = vtk.vtkActor(); a.SetMapper(m); return a

def _screw_actor(s):
    import vtk
    d = np.asarray(s['dir']); L = s['length']; p0 = np.asarray(s['start']) - d*22  # mostra 22 mm do lado de fora
    c = vtk.vtkCylinderSource(); c.SetResolution(16); c.SetRadius(1); c.SetHeight(1); c.SetCenter(0, 0, 0)
    tf = vtk.vtkTransform(); tf.RotateZ(-90); tf.Translate(0, .5, 0)  # eixo Y -> X, base na origem
    f0 = vtk.vtkTransformPolyDataFilter(); f0.SetInputConnection(c.GetOutputPort()); f0.SetTransform(tf)
    a = _oriented(f0, p0, d, (L, max(3.2, s['diameter']), max(3.2, s['diameter']))); a.GetProperty().SetColor(*SCREW); a.GetProperty().SetAmbient(.45); return a

def _arrow_actor(p0, p1):
    import vtk
    a = vtk.vtkArrowSource(); a.SetTipLength(.28); a.SetTipRadius(.1); a.SetShaftRadius(.035)
    p0 = np.asarray(_vec(p0)); p1 = np.asarray(_vec(p1)); v = p1 - p0; L = float(np.linalg.norm(v))
    act = _oriented(a, p0, v/L, (L, 220, 220)); act.GetProperty().SetColor(.2, .2, .2); act.GetProperty().SetAmbient(.5); return act

def _capsule(p0, p1, r, col=MANNEQUIN):
    import vtk
    ls = vtk.vtkLineSource(); ls.SetPoint1(*p0); ls.SetPoint2(*p1); tb = vtk.vtkTubeFilter(); tb.SetInputConnection(ls.GetOutputPort()); tb.SetRadius(r); tb.SetNumberOfSides(24); tb.CappingOn()
    out = []
    for src in [tb] + [vtk.vtkSphereSource() for _ in range(2)]:
        if isinstance(src, vtk.vtkSphereSource):
            src.SetCenter(*(p0 if len(out) == 1 else p1)); src.SetRadius(r); src.SetThetaResolution(24); src.SetPhiResolution(16)
        m = vtk.vtkPolyDataMapper(); m.SetInputConnection(src.GetOutputPort()); a = vtk.vtkActor(); a.SetMapper(m)
        a.GetProperty().SetColor(*col); a.GetProperty().SetAmbient(.35); out.append(a)
    return out

def _render(out, items, size, cam, zoom, focal, frame, anchors_spec, ground=None):
    """items: atores VTK; anchors_spec: lista de (nome, ponto 3D) e cotas ('D', p1, p2, texto)."""
    import vtk
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(*size); win.SetMultiSamples(8)
    try:
        for a in items: ren.AddActor(a)
        if ground:
            x0, y0, x1, y1, z = ground; gp = vtk.vtkPlaneSource(); gp.SetOrigin(x0, y0, z); gp.SetPoint1(x1, y0, z); gp.SetPoint2(x0, y1, z)
            gm = vtk.vtkPolyDataMapper(); gm.SetInputConnection(gp.GetOutputPort()); ga = vtk.vtkActor(); ga.SetMapper(gm); ga.GetProperty().SetColor(.94, .94, .93); ga.GetProperty().SetAmbient(.9); ren.AddActor(ga)
        lo, hi = np.asarray(frame[0], float), np.asarray(frame[1], float); f = np.asarray(focal, float) if focal is not None else (lo + hi)/2
        d = _unit(cam); c = ren.GetActiveCamera(); c.SetFocalPoint(*f); c.SetPosition(*(f + d*3000)); c.SetViewUp(0, 0, 1) if abs(d[2]) < .98 else c.SetViewUp(0, 1, 0)
        ren.ResetCamera(*[v for pair in zip(lo, hi) for v in pair])
        if focal is not None: dd = c.GetDistance(); c.SetFocalPoint(*f); c.SetPosition(*(f + d*dd))
        c.Zoom(zoom); lk = vtk.vtkLightKit(); lk.AddLightsToRenderer(ren); win.Render()
        co = vtk.vtkCoordinate(); co.SetCoordinateSystemToWorld()
        def pr(p): co.SetValue(*[float(x) for x in p]); x, y = co.GetComputedDisplayValue(ren); return [x, size[1] - y]
        an = {}
        for a in anchors_spec:
            if a[0] == 'D': an[f'D{len([k for k in an if k.startswith("D")])}'] = pr(a[1]) + pr(a[2]) + [a[3]]
            else: an[a[0]] = pr(a[1])
        cap = vtk.vtkWindowToImageFilter(); cap.SetInput(win); cap.ReadFrontBufferOff(); cap.Update()
        w = vtk.vtkPNGWriter(); w.SetFileName(str(out)); w.SetInputConnection(cap.GetOutputPort()); w.Write()
        with Image.open(out) as im:
            if len(im.getcolors(size[0]*size[1]) or []) < 2: raise ValueError('render vazio')
        return an
    finally: win.Finalize()

# ----------------------------------------------------------------------------- vistas de etapa
def _mesh_map(project):
    from render_solid import meshes
    return {m['id']: m for m in meshes(project)}

def render_step_view(project, present, new, view, out, meshes=None, colors=None):
    """view: move, arrows, glue, tape, extras, screws, marks, dims, labels, xray, ghost, camera, zoom, focal."""
    meshes = meshes or _mesh_map(project); ids = set(meshes); colors = colors or {}
    allowed = {'name', 'move', 'arrows', 'glue', 'tape', 'extras', 'screws', 'marks', 'dims', 'labels', 'xray', 'ghost', 'camera', 'zoom', 'focal', 'caption', 'front', 'size', 'subassembly'}
    if set(view) - allowed: raise ValueError('campo de vista desconhecido: ' + ', '.join(sorted(set(view) - allowed)))
    if 'subassembly' in view:  # submontagem (estilo LEGO): mostra só as peças listadas, mais as novas
        sub = set(view['subassembly'])
        if not sub <= set(present): raise ValueError('submontagem com peça ainda não montada')
        present = [k for k in present if k in sub or k in new]
    move = {k: _vec(v) for k, v in view.get('move', {}).items()}
    if not set(move) <= set(new) or not set(present) <= ids: raise ValueError('só peças novas podem ser afastadas')
    ghost = view.get('ghost', []); xray = set(view.get('xray', []))
    items = []; boxes = []
    for k in list(present) + list(ghost):
        m = meshes[k]; off = move.get(k, [0, 0, 0]); boxes.append((m['vertices'] + off))
        if k in ghost: items += _actor(_polydata(m['vertices'], m['faces']), (.75, .75, .75), .18, False, off); continue
        col = NEW if k in new else (_hex(colors[k]) if k in colors else PLY)
        items += _actor(_polydata(m['vertices'], m['faces']), col, .45 if k in xray else 1.0, True, off)
    for key, col in (('glue', GLUE), ('tape', TAPE)):
        for s in view.get(key, []): items += _actor(_strip_pd(s), col, 1.0, False)
    for e in view.get('extras', []): items += _actor(_strip_pd(e), _hex(e.get('color', '#1D9E75')), 1.0, False)
    screws = expand_screws(view.get('screws', [])); items += [_screw_actor(s) for s in screws]
    items += [_arrow_actor(a, b) for a, b in view.get('arrows', [])]
    allv = np.concatenate(boxes); frame = (allv.min(0), allv.max(0))
    spec = []
    for lab in view.get('labels', [k for k in new] + list(ghost)):
        if isinstance(lab, str):
            m = meshes[lab]; c = (m['vertices'].min(0) + m['vertices'].max(0))/2 + np.asarray(move.get(lab, [0, 0, 0])); spec.append((lab, c))
        else: spec.append((_text(lab[0], 40), _vec(lab[1])))
    for n, p in view.get('marks', []): spec.append((f'#{int(n)}', _vec(p)))
    for p1, p2, t in view.get('dims', []): spec.append(('D', _vec(p1), _vec(p2), _text(t, 20)))
    size = tuple(view.get('size', (1000, 760)))
    an = _render(out, items, size, view.get('camera', (-1, -1.35, .85)), _num(view.get('zoom', 1), .2, 5), view.get('focal'), frame, spec)
    return dict(image=str(out), anchors=an, screws=screws)

def thumbnails(project, root, meshes=None):
    meshes = meshes or _mesh_map(project); root = Path(root); root.mkdir(parents=True, exist_ok=True); out = {}
    for k, m in meshes.items():
        f = root/f'{k}.png'; v = m['vertices']
        _render(f, _actor(_polydata(v, m['faces']), (.98, .55, .2)), (320, 240), (-1, -1.4, .9), 1.2, None, (v.min(0), v.max(0)), [])
        out[k] = str(f)
    return out

# ----------------------------------------------------------------------------- boneco em escala
ERGO = {'altura_sentada': .54, 'olhos_sentada': .46, 'ajoelhada': .725, 'cotovelo_ajoelhada': .38, 'engatinhando': .43, 'cotovelo_em_pe': .61, 'quadril': .50}

def ergonomics(stature_mm):
    """Razões médias aproximadas (não normativas) para planejar; medir a criança real no teste de alturas."""
    H = _num(stature_mm, 700, 2000)
    return dict(stature_mm=H, approx_mm={k: round(v*H) for k, v in ERGO.items()}, basis='proporções médias aproximadas; conferir com medição da criança', normative=False)

def _pose(kind, H, x, y, ground, heading, hands=None):
    s = H/1200.0; c, sn = math.cos(math.radians(heading)), math.sin(math.radians(heading))
    def P(fw, sd, z): return (x + (fw*c - sd*sn)*s, y + (fw*sn + sd*c)*s, ground + z*s)
    if kind == 'em_pe':
        J = {'pe_e': P(130, 75, 30), 'pe_d': P(130, -75, 30), 'tornozelo_e': P(0, 75, 60), 'tornozelo_d': P(0, -75, 60), 'joelho_e': P(10, 75, 330), 'joelho_d': P(10, -75, 330),
             'quadril_e': P(0, 75, 610), 'quadril_d': P(0, -75, 610), 'pelve': P(0, 0, 660), 'pescoco': P(0, 0, 930), 'ombro_e': P(0, 135, 935), 'ombro_d': P(0, -135, 935),
             'cotovelo_e': P(10, 150, 735), 'cotovelo_d': P(10, -150, 735), 'punho_e': P(30, 150, 545), 'punho_d': P(30, -150, 545), 'cabeca': P(0, 0, 1104)}
    elif kind == 'sentada':
        J = {'quadril_e': P(0, 85, 75), 'quadril_d': P(0, -85, 75), 'pelve': P(0, 0, 110), 'joelho_e': P(170, 250, 95), 'joelho_d': P(170, -250, 95),
             'tornozelo_e': P(210, -70, 55), 'tornozelo_d': P(210, 70, 55), 'pe_e': P(170, -150, 45), 'pe_d': P(170, 150, 45), 'pescoco': P(20, 0, 410),
             'ombro_e': P(15, 130, 410), 'ombro_d': P(15, -130, 410), 'cotovelo_e': P(190, 170, 330), 'cotovelo_d': P(190, -170, 330), 'punho_e': P(300, 90, 420), 'punho_d': P(300, -90, 420), 'cabeca': P(30, 0, 555)}
    elif kind == 'ajoelhada':
        J = {'joelho_e': P(0, 80, 50), 'joelho_d': P(0, -80, 50), 'tornozelo_e': P(-300, 80, 45), 'tornozelo_d': P(-300, -80, 45), 'pe_e': P(-380, 80, 60), 'pe_d': P(-380, -80, 60),
             'quadril_e': P(15, 80, 320), 'quadril_d': P(15, -80, 320), 'pelve': P(20, 0, 350), 'pescoco': P(95, 0, 650), 'ombro_e': P(95, 135, 650), 'ombro_d': P(95, -135, 650),
             'cotovelo_e': P(250, 150, 470), 'cotovelo_d': P(250, -150, 470), 'punho_e': P(300, 60, 480), 'punho_d': P(300, -60, 480), 'cabeca': P(125, 0, 800)}
    elif kind == 'engatinhando':
        J = {'joelho_e': P(0, 90, 50), 'joelho_d': P(0, -90, 50), 'tornozelo_e': P(-310, 90, 45), 'tornozelo_d': P(-310, -90, 45), 'pe_e': P(-380, 90, 70), 'pe_d': P(-380, -90, 70),
             'quadril_e': P(20, 85, 300), 'quadril_d': P(20, -85, 300), 'pelve': P(40, 0, 320), 'pescoco': P(330, 0, 500), 'ombro_e': P(320, 130, 490), 'ombro_d': P(320, -130, 490),
             'cotovelo_e': P(330, 150, 280), 'cotovelo_d': P(330, -150, 280), 'punho_e': P(340, 140, 80), 'punho_d': P(340, -140, 80), 'cabeca': P(430, 0, 580)}
    else: raise ValueError('pose desconhecida: em_pe, sentada, ajoelhada ou engatinhando')
    if hands:
        up, fo = .17*H, .16*H
        for side, target in zip(('e', 'd'), hands):
            sh = np.asarray(J['ombro_' + side]); t = np.asarray(_vec(target)); v = t - sh; L = float(np.linalg.norm(v))
            if L > up + fo - 1: raise ValueError('mão fora do alcance do boneco')
            a = (up*up - fo*fo + L*L)/(2*L); h = math.sqrt(max(0, up*up - a*a)); base = sh + v/L*a
            pole = np.cross(v/L, np.cross([0, 0, -1], v/L)); pole = pole/np.linalg.norm(pole) if np.linalg.norm(pole) > 1e-6 else np.array([0, 0, -1.])
            J['cotovelo_' + side] = tuple(base + pole*h); J['punho_' + side] = tuple(t)
    return J

def _mannequin(J, H):
    s = H/1200.0; seg = [('pelve', 'pescoco', 85), ('pescoco', 'cabeca', 30), ('ombro_e', 'cotovelo_e', 30), ('cotovelo_e', 'punho_e', 26), ('ombro_d', 'cotovelo_d', 30), ('cotovelo_d', 'punho_d', 26),
                         ('quadril_e', 'joelho_e', 46), ('joelho_e', 'tornozelo_e', 36), ('quadril_d', 'joelho_d', 46), ('joelho_d', 'tornozelo_d', 36), ('tornozelo_e', 'pe_e', 30), ('tornozelo_d', 'pe_d', 30),
                         ('ombro_e', 'ombro_d', 40), ('quadril_e', 'quadril_d', 60)]
    import vtk
    acts = []
    for a, b, r in seg: acts += _capsule(J[a], J[b], r*s)
    sp = vtk.vtkSphereSource(); sp.SetCenter(*J['cabeca']); sp.SetRadius(96*s); sp.SetThetaResolution(32); sp.SetPhiResolution(24)
    m = vtk.vtkPolyDataMapper(); m.SetInputConnection(sp.GetOutputPort()); h = vtk.vtkActor(); h.SetMapper(m); h.GetProperty().SetColor(*MANNEQUIN); h.GetProperty().SetAmbient(.35)
    return acts + [h]

def render_scene(project, scene, out, meshes=None):
    """Cena pintada em escala: cores por peça, decalques, bonecos (pose, x, y, ground, heading, hands), corte, cotas."""
    meshes = meshes or _mesh_map(project); H = _num(scene.get('stature_mm', 1200), 700, 2000); colors = scene.get('colors', {})
    clip = scene.get('clip'); items = []; allv = []
    for k, m in meshes.items():
        col = _hex(colors[k]) if k in colors else PLY; items += _actor(_polydata(m['vertices'], m['faces']), col, 1, True, clip=clip); allv.append(m['vertices'])
    for d in scene.get('decals', []): items += _actor(_strip_pd(d), _hex(d['color']), 1, False, clip=clip)
    for p in scene.get('people', []):
        J = _pose(p['pose'], H, _num(p['x']), _num(p['y']), _num(p.get('ground', 0)), _num(p.get('heading', 0)), p.get('hands'))
        items += _mannequin(J, H); allv.append(np.array(list(J.values())))
    a = np.concatenate(allv); lo, hi = a.min(0) - 60, a.max(0) + 60
    if scene.get('frame'): lo, hi = np.minimum(lo, scene['frame'][0]), np.maximum(hi, scene['frame'][1])
    spec = [('D', _vec(p1), _vec(p2), _text(t, 24)) for p1, p2, t in scene.get('dims', [])] + [(n, _vec(p)) for n, p in scene.get('labels', [])]
    an = _render(out, items, tuple(scene.get('size', (1100, 850))), scene.get('camera', (-1, -1.3, .5)), _num(scene.get('zoom', 1), .2, 5), scene.get('focal'),
                 (lo, hi), spec, ground=scene.get('ground'))
    return dict(image=str(out), anchors=an, stature_mm=H, ergonomics=ergonomics(H))

# ----------------------------------------------------------------------------- pintura e corte
def estimate_paint(project, finishes, coverage_m2_per_l=10.0, coats=None, waste=0.15, cans_ml=(225, 900, 3600)):
    """Área por cor de peças em perfil: faces A/B = perfil − recortes; bordas = perímetro × espessura.
    finishes: {id: {'face_a': cor, 'face_b': cor, 'edges': cor}}; 'bands': [{'part','face','polygon','color'}] sobrepõem cores na face."""
    from shapely.geometry import Polygon
    from project_cli import check
    check(project); parts = {p['id']: p for p in project['parts']}; areas = {}
    cov = _num(coverage_m2_per_l, 1, 40); coats = coats or {}
    def add(c, a): areas[c] = areas.get(c, 0) + a
    face = {}
    for pid, f in finishes.items():
        if pid == 'bands': continue
        if pid not in parts: raise ValueError('peça desconhecida no acabamento: ' + pid)
        p = parts[pid]; poly = Polygon(p['profile'])
        for c in p.get('cutouts', []): poly = poly.difference(Polygon(c))
        face[pid] = poly
        for side in ('face_a', 'face_b'):
            if f.get(side): add(f[side], poly.area/1e6)
        if f.get('edges'): add(f['edges'], poly.length*p['thickness']/1e6)
    for b in finishes.get('bands', []):
        base = finishes[b['part']][b['face']]; inter = face[b['part']].intersection(Polygon(b['polygon'])).area/1e6
        add(base, -inter); add(b['color'], inter)
    out = []
    for c, a in sorted(areas.items()):
        n = int(coats.get(c, 2)); ml = a*n/cov*1000*(1 + waste); can = next((v for v in cans_ml if v >= ml), None)
        out.append(dict(color=c, area_m2=round(a, 4), coats=n, ml=round(ml), can_ml=can))
    return dict(project_id=project['project_id'], revision=project['revision'], project_sha256=fingerprint(project), coverage_m2_per_l=cov, waste=waste, colors=out,
                limitations=['rendimento declarado, confira na lata', 'só peças em perfil (painéis); sólidos especiais ficam fora', 'sem perda por absorção específica do material'])

def cut_sequence(cut_plan):
    """Numera os cortes guilhotinados já registrados por plan_cut, na ordem em que a heurística os produziu."""
    boards = []
    for b in cut_plan['boards']:
        lines = []
        for i, c in enumerate(b['cuts'], 1):
            x, y, w, h = c['parent']
            seg = [[c['at'], y], [c['at'], y + h]] if c['axis'] == 'x' else [[x, c['at']], [x + w, c['at']]]
            lines.append(dict(number=i, axis=c['axis'], at_mm=c['at'], segment_mm=seg, parent_mm=c['parent']))
        boards.append(dict(id=b['id'], size_mm=b['size_mm'], placements=b['placements'], cuts=lines))
    return dict(project_id=cut_plan['project_id'], revision=cut_plan['revision'], boards=boards, note='ordem da heurística guilhotinada: confirme com o operador da serra')

def draw_cut_sheet(seq, out, names=None):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    names = names or {}; n = len(seq['boards']); fig, axs = plt.subplots(n, 1, figsize=(9, 5.2*n)); axs = np.atleast_1d(axs)
    for ax, b in zip(axs, seq['boards']):
        W, Hh = b['size_mm']; ax.add_patch(Rectangle((0, 0), W, Hh, fc='#f4f4f4', ec='k', lw=1.4))
        for p in b['placements']:
            x, y, w, h = p['rect_mm']; ax.add_patch(Rectangle((x, y), w, h, fc='#EADBC0', ec='#6b5a44'))
            fs = max(6.0, min(10.5, min(w, h)/max(W, Hh)*60)); nm = names.get(p['id'], p['name'])
            lab = f"{p['id']}\n{nm[:max(6, int(w/(fs*9)))]}\n{w:g} × {h:g}" if h > 150 and w > 200 else f"{p['id']}\n{w:g} × {h:g}"
            ax.text(x + w/2, y + h/2, lab, ha='center', va='center', fontsize=fs, fontweight='bold')
        r = max(W, Hh)*.02
        for c in b['cuts']:
            (x0, y0), (x1, y1) = c['segment_mm']; ax.plot([x0, x1], [y0, y1], c='#D21E1E', lw=2, ls=(0, (6, 3)))
            ax.add_patch(Circle(((x0+x1)/2, (y0+y1)/2), r, fc='#D21E1E', ec='white')); ax.text((x0+x1)/2, (y0+y1)/2, str(c['number']), ha='center', va='center', color='white', fontsize=10, fontweight='bold')
        ax.set_xlim(-30, W + 30); ax.set_ylim(-30, Hh + 40); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(f"{b['id']} · {W:g} × {Hh:g} · cortes na ordem dos números", loc='left', fontsize=11)
    fig.tight_layout(); fig.savefig(out, dpi=140); plt.close(fig); return str(out)

# ----------------------------------------------------------------------------- composição das páginas
W_PAGE, M = 1080, 48
OR = (242, 110, 30); INK = (30, 30, 30); GRY = (110, 110, 110); GRN = (25, 158, 117); AMB = (186, 117, 23); PUR = (83, 74, 183); DIM = (95, 95, 95)
LEG = {'nova': (OR, 'peça nova'), 'parafuso': ((210, 30, 30), 'parafuso'), 'cola': ((247, 214, 26), 'cola'), 'fita': ((64, 140, 242), 'fita crepe'), 'gabarito': ((25, 158, 117), 'gabarito')}

def _wrap(d, text, font, width):
    words = text.split(); lines = []; cur = ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def _crop(path, pad=24):
    im = Image.open(path).convert('RGB'); bb = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).getbbox() or (0, 0, *im.size)
    box = (max(0, bb[0]-pad), max(0, bb[1]-pad), min(im.width, bb[2]+pad), min(im.height, bb[3]+pad)); return im.crop(box), box[:2]

class _Page:
    def __init__(self):
        self.im = Image.new('RGB', (W_PAGE, 9000), 'white'); self.d = ImageDraw.Draw(self.im); self.y = 0; self.placed = []
    def circ(self, x, y, n, r=19):
        self.d.ellipse((x-r, y-r, x+r, y+r), fill=OR, outline=(255, 255, 255), width=3); self.d.text((x, y+1), str(n), font=_font(r+5, True), fill=(255, 255, 255), anchor='mm')
    def tag(self, ax, ay, txt, fs=24):
        f = _font(fs, True); w = self.d.textlength(txt, font=f); h = fs*1.5
        for dx, dy in ((0, 0), (w+40, 0), (-w-40, 0), (0, -h-12), (0, h+12), (w+40, -h-12), (-w-40, h+12)):
            x, y = ax + dx, ay + dy
            if not any(abs(x-px) < (w+pw)/2+12 and abs(y-py) < h+6 for px, py, pw in self.placed): break
        if (x, y) != (ax, ay): self.d.line((ax, ay, x, y), fill=OR, width=2); self.d.ellipse((ax-4, ay-4, ax+4, ay+4), fill=OR)
        self.placed.append((x, y, w)); self.d.rounded_rectangle((x-w/2-9, y-h/2, x+w/2+9, y+h/2), 8, fill=(255, 255, 255), outline=OR, width=3); self.d.text((x, y), txt, font=f, fill=INK, anchor='mm')
    def dim(self, x1, y1, x2, y2, txt):
        L = math.hypot(x2-x1, y2-y1) or 1; nx, ny = -(y2-y1)/L*7, (x2-x1)/L*7; self.d.line((x1, y1, x2, y2), fill=DIM, width=2)
        for x, y in ((x1, y1), (x2, y2)): self.d.line((x-nx, y-ny, x+nx, y+ny), fill=DIM, width=2)
        f = _font(22); tw = self.d.textlength(txt, font=f); mx, my = (x1+x2)/2, (y1+y2)/2
        self.d.rectangle((mx-tw/2-5, my-13, mx+tw/2+5, my+13), fill=(255, 255, 255)); self.d.text((mx, my), txt, font=f, fill=DIM, anchor='mm')
    def image(self, path, anchors=None, cap='', front=None, bh=600):
        if anchors is not None: src, off = _crop(path)
        else: src, off = Image.open(path).convert('RGB'), (0, 0)
        sc = min((W_PAGE-2*M)/src.width, bh/src.height); r = src.resize((max(1, int(src.width*sc)), max(1, int(src.height*sc))), Image.LANCZOS)
        x0 = (W_PAGE - r.width)//2; y0 = self.y; self.im.paste(r, (x0, y0))
        if anchors:
            P = lambda p: (x0 + (p[0]-off[0])*sc, y0 + (p[1]-off[1])*sc); self.placed = []
            for k, v in anchors.items():
                if k.startswith('D'): self.dim(*P(v[:2]), *P(v[2:4]), v[4])
            for k, v in anchors.items():
                if k.startswith('#'): self.placed.append((*P(v), 30))
            for k, v in anchors.items():
                if not (k.startswith('D') or k.startswith('#')): self.tag(*P(v), k)
            for k, v in anchors.items():
                if k.startswith('#'): self.circ(*P(v), k[1:])
        if front:
            fx = M if front == 'L' else W_PAGE - M - 180; self.d.rounded_rectangle((fx, y0, fx+180, y0+46), 10, fill=(240, 240, 240))
            self.d.text((fx+90, y0+23), '◀ FRENTE' if front == 'L' else 'FRENTE ▶', font=_font(26, True), fill=INK, anchor='mm')
        self.y = y0 + r.height + 6
        if cap: self.d.text((W_PAGE//2, self.y+18), cap, font=_font(27), fill=GRY, anchor='mm'); self.y += 46
        self.y += 10
    def box(self, label, lines, fill, color, title_color=None):
        f = _font(30); rows = [l for t in lines for l in _wrap(self.d, t, f, W_PAGE-2*M-60)]; h = 26 + 40*len(rows) + 46
        self.d.rounded_rectangle((M, self.y, W_PAGE-M, self.y+h), 16, fill=fill); self.d.text((M+30, self.y+14), label, font=_font(24, True), fill=title_color or color)
        yy = self.y + 50
        for r in rows: self.d.text((M+30, yy), r, font=f, fill=color); yy += 40
        self.y += h + 16
    def items(self, items, numbered):
        for it in items:
            n, t = it if isinstance(it, (list, tuple)) else (None, it)
            lines = _wrap(self.d, t, _font(33), W_PAGE-2*M-52)
            if n and numbered: self.circ(M+18, self.y+19, n, r=18)
            else: self.d.ellipse((M+10, self.y+12, M+26, self.y+28), fill=OR)
            for ln in lines: self.d.text((M+52, self.y), ln, font=_font(33), fill=INK); self.y += 45
            self.y += 12
    def done(self): return self.im.crop((0, 0, W_PAGE, max(self.y + 30, 1350)))

def _step_page(k, s, views, thumbs, origins, sizes, names):
    pg = _Page(); d = pg.d
    d.rectangle((0, 0, W_PAGE, 14), fill=OR); d.text((M, 34), s.get('group', ''), font=_font(25, True), fill=OR)
    d.rounded_rectangle((M, 78, M+120, 198), 18, fill=INK); d.text((M+60, 140), str(k), font=_font(66, True), fill=(255, 255, 255), anchor='mm')
    lines = _wrap(d, s['title'], _font(46, True), W_PAGE-M-M-145); yy = 78 + 60 - 28*len(lines)
    for ln in lines: d.text((M+145, yy), ln, font=_font(46, True), fill=INK); yy += 56
    pg.y = 218
    if s.get('wait_before'): pg.box('ANTES', [s['wait_before']], (250, 238, 218), AMB)
    # quadro de peças (estilo LEGO): miniatura, quantidade, medida e origem
    groups = []
    for pid in s.get('add', []):
        key = (names.get(pid), sizes.get(pid), origins.get(pid))
        g = next((g for g in groups if g[0] == key), None)
        (g[1].append(pid) if g else groups.append((key, [pid])))
    screws = s.get('_screw_count', {})
    y0 = pg.y + 10; x = M + 18; y = y0 + 16
    for (nm, sz, og), ids in groups:
        if x + 170 > W_PAGE - M - 10: x = M + 18; y += 220
        t, _ = _crop(thumbs[ids[0]], 6); sc = min(170/t.width, 128/t.height); t = t.resize((max(1, int(t.width*sc)), max(1, int(t.height*sc))))
        pg.im.paste(t, (x + (170 - t.width)//2, y + (128 - t.height)//2))
        lab = ids[0] if len(ids) == 1 else (', '.join(ids) if len(ids) == 2 else f'{ids[0]}–{ids[-1]}')
        d.text((x+85, y+142), lab + (f'  ×{len(ids)}' if len(ids) > 1 else ''), font=_font(23, True), fill=INK, anchor='mm')
        if sz: d.text((x+85, y+170), str(sz), font=_font(19), fill=GRY, anchor='mm')
        if og: d.text((x+85, y+194), str(og), font=_font(19), fill=GRY, anchor='mm')
        x += 192
    y = y + 220 if groups else y
    if screws:
        x = M + 30
        for kind, q in screws.items():
            d.rectangle((x, y+12, x+80, y+20), fill=(150, 150, 150)); d.text((x+100, y+16), f'{kind}  ×{q}', font=_font(27, True), fill=INK, anchor='lm'); x += 100 + d.textlength(f'{kind}  ×{q}', font=_font(27, True)) + 50
        y += 46
    if s.get('tools'):
        for ln in _wrap(d, 'Ferramentas: ' + s['tools'], _font(24), W_PAGE-2*M-36): d.text((M+18, y), ln, font=_font(24), fill=GRY); y += 32
    if y > y0 + 20:
        d.rounded_rectangle((M, y0, W_PAGE-M, y+10), 16, outline=(210, 210, 210), width=3)
        lab = 'PEÇAS' if (groups or screws) else 'VOCÊ VAI USAR'; lw = d.textlength(lab, font=_font(22, True))
        d.rectangle((M+20, y0-14, M+36+lw, y0+12), fill=(255, 255, 255)); d.text((M+28, y0-2), lab, font=_font(22, True), fill=GRY, anchor='lm'); pg.y = y + 34
    marks = set()
    for v in views:
        pg.image(v['image'], v['anchors'], v.get('caption', ''), v.get('front')); marks |= {int(a[1:]) for a in v['anchors'] if a.startswith('#')}
    if s.get('legend'):
        x = M
        for key in s['legend']:
            col, lab = LEG[key]; d.rectangle((x, pg.y+4, x+24, pg.y+28), fill=col); d.text((x+32, pg.y+16), lab, font=_font(24), fill=GRY, anchor='lm'); x += 32 + int(d.textlength(lab, font=_font(24))) + 30
        pg.y += 50
    for im_ in s.get('figures', []): pg.image(im_['path'], None, im_.get('caption', ''), bh=im_.get('height', 700))
    pg.items(s['items'], numbered=bool(marks) or s.get('figure_numbers', False))
    if s.get('wait'): pg.box('ESPERE', [s['wait']], (250, 238, 218), AMB)
    pg.box('TAREFA DA CRIANÇA', [s['kid']], (238, 236, 254), PUR)
    pg.box('CONFIRA', [s['check']], (225, 245, 238), (8, 80, 65), GRN)
    return pg.done()

def _free_page(p):
    pg = _Page(); d = pg.d; d.rectangle((0, 0, W_PAGE, 14), fill=OR); d.text((M, 34), p.get('group', ''), font=_font(25, True), fill=OR)
    pg.y = 78
    for ln in _wrap(d, _text(p['title'], 120), _font(52, True), W_PAGE-2*M): d.text((M, pg.y), ln, font=_font(52, True), fill=INK); pg.y += 64
    pg.y += 16
    for im_ in p.get('images', []): pg.image(im_['path'], im_.get('anchors'), im_.get('caption', ''), im_.get('front'), im_.get('height', 700))
    for a, b in p.get('facts', []):
        d.text((M, pg.y), a, font=_font(29), fill=GRY)
        for ln in _wrap(d, b, _font(29, True), W_PAGE-M-430): d.text((M+420, pg.y), ln, font=_font(29, True), fill=INK); pg.y += 40
        pg.y += 4
    for store, rows in p.get('stores', []):
        d.rectangle((M, pg.y, W_PAGE-M, pg.y+50), fill=(253, 240, 230)); d.text((M+16, pg.y+25), store, font=_font(30, True), fill=OR, anchor='lm'); pg.y += 66
        for q, item, price, opt in rows:
            d.rectangle((M+8, pg.y+4, M+38, pg.y+34), outline=INK, width=3); col = GRY if opt else INK
            d.text((M+56, pg.y+2), q, font=_font(29, True), fill=col)
            for ln in _wrap(d, item + (' (opcional)' if opt else ''), _font(29), W_PAGE-2*M-300): d.text((M+170, pg.y+2), ln, font=_font(29), fill=col); pg.y += 40
            if price: d.text((W_PAGE-M, pg.y-40), price, font=_font(28), fill=col, anchor='ra')
            pg.y += 10
        pg.y += 16
    if p.get('items'): pg.items(p['items'], numbered=p.get('figure_numbers', False))
    if p.get('kid'): pg.box('TAREFA DA CRIANÇA', [p['kid']], (238, 236, 254), PUR)
    if p.get('check'): pg.box('CONFIRA', [p['check']], (225, 245, 238), (8, 80, 65), GRN)
    return pg.done()

def _section_page(n, title, sub):
    im = Image.new('RGB', (W_PAGE, 640), (253, 240, 230)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W_PAGE, 14), fill=OR)
    d.text((M, 200), f'PARTE {n}', font=_font(40, True), fill=OR); d.text((M, 260), title, font=_font(76, True), fill=INK); y = 380
    for ln in _wrap(d, sub, _font(32), W_PAGE-2*M): d.text((M, y), ln, font=_font(32), fill=GRY); y += 44
    return im

# ----------------------------------------------------------------------------- revisão e exportação
def review_illustrated_manual(project, spec):
    """Confere cobertura de peças, textos obrigatórios e coerência número no texto × número na imagem (marcas declaradas)."""
    from project_cli import check
    check(project); ids = {p['id'] for p in project['parts']}; seen = {}; problems = []; warnings = []
    steps = [s for s in spec.get('steps', []) if 'section' not in s]
    if not steps: raise ValueError('nenhuma etapa')
    for k, s in enumerate(steps, 1):
        for f in ('title', 'items', 'kid', 'check'):
            if not s.get(f): problems.append(f'passo {k}: falta {f}')
        for pid in s.get('add', []):
            if pid not in ids: problems.append(f'passo {k}: peça desconhecida {pid}')
            elif pid in seen: problems.append(f'passo {k}: {pid} já entrou no passo {seen[pid]}')
            else: seen[pid] = k
        marks = {int(n) for v in s.get('views', []) for n, _ in v.get('marks', [])}
        nums = {int(it[0]) for it in s.get('items', []) if isinstance(it, (list, tuple)) and it[0]}
        if marks and nums != marks: problems.append(f'passo {k}: números do texto {sorted(nums)} ≠ números da imagem {sorted(marks)}')
        if nums and not marks and not s.get('figure_numbers'): warnings.append(f'passo {k}: itens numerados sem números na imagem; serão mostrados como marcadores')
    missing = sorted(ids - set(seen))
    if missing: problems.append('peças que não entram em nenhum passo: ' + ', '.join(missing))
    origins = spec.get('origins', {})
    for pid in sorted(ids):
        if pid not in origins: warnings.append(f'{pid}: origem (chapa/sarrafo) não declarada')
    return dict(project_id=project['project_id'], revision=project['revision'], project_sha256=fingerprint(project), steps=len(steps), problems=problems, warnings=warnings,
                ok=not problems, status=STATUS)

def export_illustrated_manual(project, spec, root, allow_exposed_screws=False):
    """spec: title, origins {id: 'chapa A'}, sizes {id: '620 × 340'}, names, colors (vistas), pages_before/pages_after (páginas livres),
    steps [{title, group, add, views[], items, kid, check, tools, wait, wait_before, legend, figures, figure_numbers} | {section: [n, título, subtítulo]}]."""
    rev = review_illustrated_manual(project, spec)
    if not rev['ok']: raise ValueError('manual inconsistente: ' + '; '.join(rev['problems']))
    root = Path(root); root.mkdir(parents=True, exist_ok=True); dest = root/f"{project['project_id']}-R{project['revision']:03d}-manual-ilustrado"
    if dest.exists(): raise FileExistsError('manual desta revisão já exportado; não sobrescrever')
    meshes = _mesh_map(project); names = {p['id']: p['name'] for p in project['parts']}; names.update(spec.get('names', {}))
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        st = Path(tmp)/'m'; (st/'vistas').mkdir(parents=True); thumbs = thumbnails(project, st/'pecas', meshes)
        pages = []; present = []; k = 0; all_screws = []; anchors = {}
        for p in spec.get('pages_before', []): pages.append(_free_page(p))
        for s in spec['steps']:
            if 'section' in s: pages.append(_section_page(*s['section'])); continue
            k += 1; add = s.get('add', []); views = []; counts = {}
            for j, v in enumerate(s.get('views', []), 1):
                r = render_step_view(project, present + add, add, v, st/'vistas'/f'passo-{k:02d}-{j}.png', meshes, spec.get('colors'))
                r.update(caption=v.get('caption', ''), front=v.get('front')); views.append(r); anchors[Path(r['image']).name] = r['anchors']
                for sc in r['screws']:
                    key = _screw_key(sc); counts[key] = counts.get(key, 0) + 1; all_screws.append(dict(step=k, **sc))
            s2 = dict(s); s2['_screw_count'] = counts
            pages.append(_step_page(k, s2, views, thumbs, spec.get('origins', {}), spec.get('sizes', {}), names)); present += add
        for p in spec.get('pages_after', []): pages.append(_free_page(p))
        issues = check_screws(project, all_screws) if all_screws else []
        if issues and not allow_exposed_screws: raise ValueError(f'{len(issues)} parafuso(s) com ponta exposta ou fora da superfície; corrigir posição/comprimento: ' + json.dumps(issues[:3], ensure_ascii=False))
        for i, pg in enumerate(pages): pg.save(st/f'pagina-{i+1:02d}.png')
        pdf = st/'manual-ilustrado.pdf'; pages[0].convert('RGB').save(pdf, save_all=True, append_images=[p.convert('RGB') for p in pages[1:]], resolution=150)
        totals = {}
        for sc in all_screws: key = _screw_key(sc); totals[key] = totals.get(key, 0) + 1
        manifest = dict(project_id=project['project_id'], revision=project['revision'], project_sha256=fingerprint(project), pages=len(pages), steps=k, screws=totals,
                        screw_issues=issues, review=rev, status=STATUS)
        (st/'manifesto.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)); (st/'ancoras.json').write_text(json.dumps(anchors, ensure_ascii=False))
        dest.mkdir();
        for item in st.iterdir(): os.replace(item, dest/item.name)
    return dict(directory=str(dest), pdf=str(dest/'manual-ilustrado.pdf'), **{k: v for k, v in manifest.items() if k not in ('review',)}, warnings=rev['warnings'])
