"""Aceitação: plugin agnóstico de host (docs/host-agnostico.md)."""
import importlib.util
import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOSTS = re.compile(r'chatgpt|codex|openai|claude|gemini', re.I)
# Notas factuais sobre ferramentas de terceiros, não instruções de host.
ALLOWED = {
    'references/ferramentas-0.2.md': ['README informa problema de conectividade'],
    'references/integracoes-0.3.md': ['Design in ChatGPT/Claude'],
}
PATH_START = ('../', 'scripts/', 'engine/', 'references/')
PATH_END = ('.md', '.py', '.json', '.txt')
WRONG_BASE = ('skills/', 'parametric-cad/', 'docs/')  # relativos à raiz do plugin, à raiz skills/ ou ao checkout


def build(tmp):
    spec = importlib.util.spec_from_file_location('build_plugin', ROOT / 'tools/build_plugin.py')
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    result = mod.build(ROOT / 'plugin', tmp / 'plugin.zip', '0.0.0-teste')
    with zipfile.ZipFile(result['archive']) as z:
        z.extractall(tmp / 'installed')
    return tmp / 'installed'


def cited_paths(text):
    for span in re.findall(r'`([^`]+)`', text):
        for token in span.split():
            if token.endswith(PATH_END) and '<' not in token and token.startswith(PATH_START + WRONG_BASE):
                yield token


class Tests(unittest.TestCase):
    def test_skill_paths_resolve_in_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            installed = build(Path(tmp)); missing = []
            for skill in sorted((installed / 'skills').glob('*/SKILL.md')):
                for token in cited_paths(skill.read_text(encoding='utf-8')):
                    if token.startswith(WRONG_BASE) or not (skill.parent / token).resolve().exists():
                        missing.append(f'{skill.parent.name}: {token}')
            self.assertEqual(missing, [])

    def test_no_host_specific_names(self):
        found = []
        base = ROOT / 'plugin'
        for path in sorted(list((base / 'skills').rglob('*')) + list((base / 'references').rglob('*'))):
            if not path.is_file() or path.suffix not in ('.md', '.py', '.json'):
                continue
            rel = path.relative_to(base).as_posix()
            for n, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
                if HOSTS.search(line) and not any(a in line for a in ALLOWED.get(rel, [])):
                    found.append(f'{rel}:{n}')
        self.assertEqual(found, [])

    def test_all_manifests_agree(self):
        with tempfile.TemporaryDirectory() as tmp:
            installed = build(Path(tmp))
            manifests = [json.loads((installed / n).read_text()) for n in
                         ('plugin.json', '.codex-plugin/plugin.json', '.claude-plugin/plugin.json')]
            self.assertEqual({m['name'] for m in manifests}, {'atelie-steam'})
            self.assertEqual({m['version'] for m in manifests}, {'0.0.0-teste'})

    def test_orchestrator_points_to_host_reference(self):
        text = (ROOT / 'plugin/skills/project-orchestrator/SKILL.md').read_text(encoding='utf-8')
        self.assertIn('../../references/host-agnostico.md', text)


if __name__ == '__main__':
    unittest.main(verbosity=2)
