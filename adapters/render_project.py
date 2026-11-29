"""Visualização derivada de sólidos válidos do motor CAD, sem alterar o projeto."""
from pathlib import Path
import math, tempfile, os, shutil
import cadquery as cq
import cairosvg
from PIL import Image, ImageDraw, ImageFont
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from cadquery.occ_impl.exporters.svg import getSVG


def projection(solids, camera, width=920, height=540):
    model = cq.Compound.makeCompound(solids)
    if camera != (0, 0, 1):
        axis = gp_Ax2(gp_Pnt(), gp_Dir(*camera))
        angle = 90 - math.degrees(math.atan2(axis.YDirection().Z(), axis.XDirection().Z()))
        model = model.rotate((0,0,0), camera, angle)
    return getSVG(model, dict(width=width, height=height, marginLeft=32, marginTop=32,
                 showAxes=False, showHidden=False, projectionDir=camera, strokeColor=(38,58,59)))


def render_model(project, root):
    from project_cli import check
    shapes = [solid for solid, _ in check(project)]
    model = cq.Compound.makeCompound(shapes)
    bb = model.BoundingBox()
    center = cq.Vector((bb.xmin+bb.xmax)/2,(bb.ymin+bb.ymax)/2,(bb.zmin+bb.zmax)/2)
    exploded = [s.translate((s.Center()-center)*0.5) for s in shapes]
    views = [('perspectiva',shapes,(1,-2,1.2),'01  PERSPECTIVA'),
             ('frente',shapes,(0,-1,0),'02  FRENTE'),
             ('superior',shapes,(0,0,1),'03  SUPERIOR'),
             ('explodido',exploded,(1,-2,1.2),'04  EXPLODIDO — separação ilustrativa')]
    root=Path(root); root.mkdir(parents=True,exist_ok=True)
    dest=root/f"{project['project_id']}-R{project['revision']:03d}-visual"
    if dest.exists(): raise FileExistsError('visualização já exportada; não sobrescrever')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage=Path(tmp)
        canvas=Image.new('RGB',(1920,1370),'#f6f5f0');draw=ImageDraw.Draw(canvas)
        def font(size):
            try: return ImageFont.truetype('DejaVuSans.ttf',size)
            except OSError: return ImageFont.load_default(size=size)
        draw.text((42,24),f"{project['project_id']}  /  R{project['revision']:03d}",font=font(44),fill='#264649')
        draw.text((42,80),f"{len(shapes)} componentes  |  Envelope {bb.xlen:.1f} × {bb.ylen:.1f} × {bb.zlen:.1f} mm",font=font(27),fill='#4b6262')
        for i,(name,solids,camera,label) in enumerate(views):
            svg=projection(solids,camera)
            (stage/f'{name}.svg').write_text(svg,encoding='utf-8')
            cairosvg.svg2png(bytestring=svg.encode(),write_to=str(stage/f'{name}.png'),background_color='white')
            x=24+(i%2)*948;y=128+(i//2)*580
            draw.text((x+12,y),label,font=font(22),fill='#264649')
            with Image.open(stage/f'{name}.png') as im: canvas.paste(im.convert('RGB'),(x,y+33))
        draw.text((42,1310),'Projeções CAD de arestas visíveis • sem escala de impressão • preliminar: fixações e resistência não verificadas.',font=font(21),fill='#4b6262')
        canvas.save(stage/'prancha.png')
        dest.mkdir()
        try:
            for file in stage.iterdir(): os.replace(file,dest/file.name)
        except Exception:
            shutil.rmtree(dest); raise
    return dict(directory=str(dest),files=sorted(f.name for f in dest.iterdir()),bounds_mm=[bb.xlen,bb.ylen,bb.zlen],parts=len(shapes),status='visualizacao_preliminar')
