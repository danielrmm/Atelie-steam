"""Stable stdlib entry point in an installed package or canonical checkout."""
import json
import subprocess
import sys
from pathlib import Path


def locate_engine():
    here = Path(__file__).resolve()
    candidates = [here.parent.parent / 'engine' / 'adapters', here.parents[4] / 'adapters']
    for candidate in candidates:
        if (candidate / 'workflow.py').is_file() and (candidate / 'project_brief.py').is_file():
            return candidate
    raise FileNotFoundError('Motor empacotado não localizado: restaurar o pacote Ateliê; não baixar nem substituir o pipeline silenciosamente.')


def main():
    try:
        engine = locate_engine()
        if sys.argv[1:] == ['--locate']:
            print(json.dumps(dict(ok=True, engine=str(engine), workflow=str(engine / 'workflow.py')))); return 0
        return subprocess.run([sys.executable, str(engine / 'workflow.py'), *sys.argv[1:]], cwd=Path.cwd()).returncode
    except (OSError, IndexError) as error:
        print(json.dumps(dict(ok=False, execution_mode='unavailable', message=str(error)), ensure_ascii=False)); return 1


if __name__ == '__main__': sys.exit(main())
