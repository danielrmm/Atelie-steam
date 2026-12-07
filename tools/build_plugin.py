"""Assemble canonical engine into a verified existing plugin; preserve presentation."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def build(base_plugin,output,version):
    base_plugin=Path(base_plugin).resolve();output=Path(output).resolve()
    if output.is_relative_to(base_plugin):raise ValueError('arquivo deve ficar fora do plugin de origem')
    manifest=json.loads((base_plugin/'plugin.json').read_text())
    if manifest.get('name')!='atelie-steam':raise ValueError('plugin de origem incorreto')
    if not isinstance(version,str) or not version.strip():raise ValueError('versão necessária')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='atelie-package-') as tmp:
        stage=Path(tmp)/'plugin'
        shutil.copytree(base_plugin,stage,ignore=shutil.ignore_patterns('__pycache__','*.pyc','.git'))
        engine=stage/'skills/parametric-cad/engine'
        if engine.exists():shutil.rmtree(engine)
        engine.mkdir(parents=True)
        for name in ('adapters','docs','tests','examples'):
            shutil.copytree(ROOT/name,engine/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        for name in ('AGENTS.md','CHANGELOG.md','ROADMAP.md','requirements-observed.txt','requirements-visual.txt'):
            shutil.copy2(ROOT/name,engine/name)
        # Canonical skills and helper scripts overlay the verified release; retained
        # assets stay intact. Never silently ship the previous skill instructions.
        for source in (ROOT/'plugin/skills').rglob('*'):
            if source.is_file() and '__pycache__' not in source.parts and source.suffix!='.pyc':
                target=stage/'skills'/source.relative_to(ROOT/'plugin/skills')
                target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        # Claude reads .claude-plugin/plugin.json; supply the canonical one when the base lacks it.
        claude=stage/'.claude-plugin/plugin.json'
        if not claude.exists():
            claude.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/'plugin/.claude-plugin/plugin.json',claude)
        value=json.loads(claude.read_text())
        if value.get('name')!=manifest['name']:raise ValueError('manifesto Claude com nome divergente')
        if (stage/'bin').exists():raise ValueError('diretório bin/ na raiz impede instalação no claude.ai')
        for name in ('plugin.json','.codex-plugin/plugin.json','.claude-plugin/plugin.json'):
            path=stage/name
            if path.exists():
                value=json.loads(path.read_text());value['version']=version
                path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        new=json.loads((stage/'plugin.json').read_text())
        expected=dict(manifest);expected['version']=version
        if new!=expected:raise ValueError('mudança não autorizada nos metadados')
        before={p.relative_to(base_plugin).as_posix() for p in (base_plugin/'skills').glob('*/SKILL.md')}
        after={p.relative_to(stage).as_posix() for p in (stage/'skills').glob('*/SKILL.md')}
        if before!=after:raise ValueError('conjunto de skills alterado')
        with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(stage.rglob('*')):
                if path.is_file():archive.write(path,path.relative_to(stage))
    return dict(archive=str(output),version=version,skills=len(after),size_bytes=output.stat().st_size)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--base-plugin',required=True);parser.add_argument('--output',required=True);parser.add_argument('--version',required=True)
    a=parser.parse_args();print(json.dumps(build(a.base_plugin,a.output,a.version),ensure_ascii=False))
