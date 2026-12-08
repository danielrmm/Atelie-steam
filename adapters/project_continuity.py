"""Offline source packages and a manual STEP viewer handoff; no network or billing."""
import base64
import hashlib
import json
import os
import shutil
import tempfile
import zipfile
from html import escape
from pathlib import Path
from project_brief import digest, require, validate_brief
from requirements_registry import review_requirements

VIEWER = 'https://app.webcad.ca/'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path, value): Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')


def viewer_page(title, step_path, image=None, summary=''):
    picture = '<p>Prévia não fornecida. O arquivo STEP permanece disponível abaixo.</p>'
    if image is not None:
        picture = '<img alt="Prévia do CAD" style="max-width:100%;height:auto" src="data:image/png;base64,' + base64.b64encode(Path(image).read_bytes()).decode() + '">'
    return '''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>''' + escape(title) + '''</title><style>body{font:18px/1.6 system-ui;max-width:900px;overflow-wrap:anywhere;margin:auto;padding:24px;color:#193e3c;background:#f8f7f2}a{color:#155d86}li{margin-bottom:12px}section{background:white;padding:20px;border-radius:12px}</style><h1>''' + escape(title) + '</h1><p>' + escape(summary) + '</p>' + picture + '''<section><h2>Arquivos do projeto</h2><p><a href="''' + escape(step_path, quote=True) + '''">Abrir ou baixar o STEP original</a></p><h2>Visualização opcional no WebCAD</h2><ol><li>Salve o STEP no seu dispositivo.</li><li>Abra <a href="''' + VIEWER + '''" target="_blank" rel="noopener noreferrer">WebCAD</a>.</li><li>Escolha Import → STEP e selecione o arquivo salvo.</li><li>Confira o conjunto e use a lista de peças para ocultar ou reexibir componentes.</li></ol><p>A abertura do site não envia o arquivo. A importação é uma ação separada, escolhida por você. Este pacote não faz upload nem aciona IA, exportação ou análise paga.</p><p>Guarde o STEP e os demais arquivos. O visualizador não é o arquivo mestre, e o salvamento no navegador não garante conservação permanente. Ausência de cobrança exibida não comprova gratuidade futura. Teste em Safari/iPad físico ainda pendente.</p></section><h2>Sem acesso ao serviço</h2><p>Use a prévia acima e abra o STEP em outro CAD compatível. Descompacte todo o pacote para manter os links entre arquivos. Visualização não comprova resistência ou aprovação para fabricação.</p></html>'''


def seal(directory, metadata):
    d = Path(directory)
    files = {p.relative_to(d).as_posix(): dict(sha256=sha(p), size_bytes=p.stat().st_size) for p in sorted(d.rglob('*')) if p.is_file()}
    write(d / 'manifest.json', dict(schema_version='1.0', **metadata, files=files, fabrication_released=False))


def audit_project_package(directory):
    d = Path(directory).resolve()
    try:
        manifest = json.loads((d / 'manifest.json').read_text(encoding='utf-8'))
        require(not (d / 'manifest.json').is_symlink(), 'manifesto simbólico')
        actual = {p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file() and p != d / 'manifest.json'}
        require(actual == set(manifest['files']) and manifest['fabrication_released'] is False, 'inventário divergente')
        for name, record in manifest['files'].items():
            path = d / name
            require(path.resolve().is_relative_to(d) and not path.is_symlink() and path.stat().st_size == record['size_bytes'] and sha(path) == record['sha256'], 'arquivo divergente: ' + name)
        if manifest['kind'] == 'project_source':
            p, b, r = [json.loads((d / name).read_text(encoding='utf-8')) for name in ('project.json', 'brief.json', 'requirements.json')]
            require(p['project_id'] == b['project_id'] == manifest['project_id'] and p['revision'] == manifest['revision'] and digest(p) == manifest['project_sha256'] and digest(b) == manifest['brief_sha256'] and digest(r) == manifest['requirements_sha256'], 'identidade das entradas diverge')
            require(review_requirements(r, b, p['revision'], p)['consistent'], 'requisitos contraditórios')
            require(all(name in actual for name in ('cad/montagem.step', 'preview.png', 'abrir-projeto.html')), 'saídas obrigatórias ausentes')
        elif manifest['kind'] == 'step_view':
            require(sha(d / 'modelo.step') == manifest['source_sha256'] and 'abrir-projeto.html' in actual, 'STEP não corresponde à origem')
        else: raise ValueError('tipo de pacote desconhecido')
        return dict(integrity=True, manifest=manifest, fabrication_released=False)
    except (OSError, ValueError, KeyError, TypeError) as error:
        return dict(integrity=False, error=str(error), fabrication_released=False)


def archive(directory):
    d = Path(directory); target = d.with_suffix('.zip')
    require(not target.exists(), 'pacote já existe; não sobrescrever')
    with zipfile.ZipFile(target, 'x', zipfile.ZIP_DEFLATED) as z:
        for path in sorted(d.rglob('*')):
            if path.is_file(): z.write(path, path.relative_to(d))
    return str(target)


def export_project_package(project, brief, requirements, root):
    from project_cli import export_project, verify_project
    from project_brief import readiness
    from render_project import render_model
    require(validate_brief(brief)['ready_for_detailed_model'], 'brief incompleto')
    registry = review_requirements(requirements, brief, project['revision'], project)
    require(registry['consistent'], 'requisitos contradizem brief: ' + '; '.join(registry['issues']))
    require(readiness(brief, project, verify_project(project))['maturity'] == 'M2', 'geometria/envelope não verificados')
    root = Path(root); root.mkdir(parents=True, exist_ok=True)
    destination = root / f"{project['project_id']}-R{project['revision']:03d}-fonte"
    require(not destination.exists() and not destination.with_suffix('.zip').exists(), 'pacote da revisão já existe')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        tmp = Path(tmp); out = tmp / 'source'; out.mkdir()
        cad = export_project(project, tmp / 'cad'); shutil.copytree(cad['directory'], out / 'cad')
        visual = render_model(project, tmp / 'visual'); shutil.copy2(Path(visual['directory']) / 'prancha.png', out / 'preview.png')
        for name, value in [('project.json', project), ('brief.json', brief), ('requirements.json', requirements)]: write(out / name, value)
        (out / 'retomar.md').write_text('Retomar este projeto lendo brief.json, requirements.json e project.json. Preservar o uso principal e o histórico do registro. Conferir manifest.json antes de alterar. Não usar salvamento do visualizador como cópia mestre.\n\n' + '\n'.join('- ' + x['id'] + ': ' + x['text'] for x in registry['entries'] if x['status'] == 'active'), encoding='utf-8')
        (out / 'abrir-projeto.html').write_text(viewer_page(project['project_id'] + f" — R{project['revision']:03d}", 'cad/montagem.step', out / 'preview.png', 'Pacote de origem editável. Preserve todos os arquivos e revise as hipóteses antes de continuar.'), encoding='utf-8')
        seal(out, dict(kind='project_source', project_id=project['project_id'], revision=project['revision'], project_sha256=digest(project), brief_sha256=digest(brief), requirements_sha256=digest(requirements), external_upload=False, paid_actions=[]))
        require(audit_project_package(out)['integrity'], 'pacote de origem falhou na auditoria'); os.replace(out, destination)
    return dict(directory=str(destination), archive=archive(destination), audit=audit_project_package(destination), external_upload=False, paid_actions=[])


def restore_project_session(directory):
    check = audit_project_package(directory)
    require(check['integrity'] and check['manifest']['kind'] == 'project_source', 'pacote de retomada inválido')
    d = Path(directory)
    return dict(project=json.loads((d / 'project.json').read_text(encoding='utf-8')), brief=json.loads((d / 'brief.json').read_text(encoding='utf-8')), requirements=json.loads((d / 'requirements.json').read_text(encoding='utf-8')), audit=check, automatic_memory=False)


def prepare_step_view(step_file, root, expected_sha256=None, expected_bodies=None):
    """Import/check the exact source, copy it byte-for-byte; never rebuild/export STEP."""
    import cadquery as cq
    from render_project import projection
    import cairosvg
    source = Path(step_file)
    require(source.is_file() and source.suffix.lower() in ('.step', '.stp'), 'selecionar arquivo STEP existente')
    original = sha(source)
    require(expected_sha256 is None or original == expected_sha256, 'STEP diverge do hash esperado')
    model = cq.importers.importStep(str(source)); solids = model.solids().vals()
    require(solids and all(s.isValid() for s in solids), 'STEP sem sólidos válidos')
    if expected_bodies is not None: require(type(expected_bodies) is int and expected_bodies > 0 and len(solids) == expected_bodies, 'contagem de corpos diverge')
    root = Path(root); root.mkdir(parents=True, exist_ok=True); destination = root / ('STEP-' + original[:16])
    require(not destination.exists() and not destination.with_suffix('.zip').exists(), 'consulta já preparada; não sobrescrever')
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        out = Path(tmp) / 'view'; out.mkdir(); shutil.copy2(source, out / 'modelo.step')
        svg = projection(solids, (1, -2, 1.2)); cairosvg.svg2png(bytestring=svg.encode(), write_to=str(out / 'preview.png'), background_color='white')
        (out / 'abrir-projeto.html').write_text(viewer_page(source.name, 'modelo.step', out / 'preview.png', str(len(solids)) + ' corpos importados localmente. Prévia derivada deste STEP, sem recriar sua geometria.'), encoding='utf-8')
        bb = cq.Compound.makeCompound(solids).BoundingBox()
        seal(out, dict(kind='step_view', source_name=source.name, source_sha256=original, imported_bodies=len(solids), bounds_mm=[bb.xlen, bb.ylen, bb.zlen], units='mm (interpretação do importador CAD)', external_upload=False, paid_actions=[]))
        require(sha(source) == original and audit_project_package(out)['integrity'], 'integridade do STEP não preservada'); os.replace(out, destination)
    return dict(directory=str(destination), archive=archive(destination), source_sha256=original, imported_bodies=len(solids), audit=audit_project_package(destination), external_upload=False, paid_actions=[])
