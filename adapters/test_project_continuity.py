import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from test_workflow import brief, part, request
from project_brief import validate_brief, digest
from requirements_registry import new_requirements, amend_requirements, current_requirements, review_requirements
from workflow import run_workflow


def registry(b):
    return new_requirements(b['project_id'], [dict(id='USE', text='Uso principal do cenário sintético', origin='user', status='active', introduced_revision=1, basis='Resposta exclusivamente simulada', bindings=[dict(path='/fields/purpose/value', value=b['fields']['purpose']['value'])])])


class RequirementsTests(unittest.TestCase):
    def test_three_changes_preserve_user_requirement(self):
        b = brief(); r = registry(b)
        for i in range(2, 5):
            row = dict(id='CHANGE' + str(i), text='Alteração acessória simulada', origin='assumption', status='active', introduced_revision=i, basis='Teste', bindings=[])
            r = amend_requirements(r, r['version'], i, [row])
        resumed = json.loads(json.dumps(r))
        self.assertEqual(current_requirements(resumed)[0], current_requirements(registry(b))[0])
        self.assertTrue(review_requirements(resumed, b, 4)['consistent'])

    def test_user_change_needs_decision(self):
        r = registry(brief()); row = current_requirements(r)[0]; row['text'] = 'Uso invertido'
        with self.assertRaisesRegex(ValueError, 'decisão'): amend_requirements(r, 1, 2, [row])
        changed = amend_requirements(r, 1, 2, [row], {'USE': 'Usuário escolheu a alternativa, registro simulado'})
        self.assertEqual(changed['events'][0]['changes'][0]['before']['text'], 'Uso principal do cenário sintético')

    def test_retirement_keeps_history(self):
        r = registry(brief()); row = current_requirements(r)[0]; row['status'] = 'retired'
        r = amend_requirements(r, 1, 2, [row], {'USE': 'Retirada explícita simulada'})
        self.assertEqual(r['baseline'][0]['status'], 'active')
        self.assertEqual(current_requirements(r)[0]['status'], 'retired')

    def test_origin_cannot_be_laundered(self):
        r = registry(brief()); row = current_requirements(r)[0]; row['origin'] = 'assumption'
        with self.assertRaisesRegex(ValueError, 'origem'): amend_requirements(r, 1, 2, [row], {'USE': 'teste'})

    def test_stale_registry_version(self):
        r = registry(brief())
        with self.assertRaisesRegex(ValueError, 'conflito'): amend_requirements(r, 2, 2, current_requirements(r))

    def test_replay_detects_edited_before_snapshot(self):
        r = registry(brief()); row = current_requirements(r)[0]; row['text'] = 'Nova escolha'
        r = amend_requirements(r, 1, 2, [row], {'USE': 'Simulação'})
        r['events'][0]['changes'][0]['before']['text'] = 'Outra origem'
        with self.assertRaisesRegex(ValueError, 'inconsistente'): current_requirements(r)

    def test_binding_conflict_blocks_before_preflight(self):
        b = brief(); r = registry(b); b['fields']['purpose']['value'] = 'Outro uso'
        with tempfile.TemporaryDirectory() as d, patch('workflow.probe') as probe:
            out = run_workflow(b, request(), d, requirements=r, require_requirements=True)
            self.assertEqual(out['status'], 'blocked_requirement_conflict'); probe.assert_not_called()
            self.assertTrue((Path(out['directory']) / 'requirements.json').is_file())

    def test_missing_registry_on_protected_workflow(self):
        with tempfile.TemporaryDirectory() as d, patch('workflow.probe') as probe:
            out = run_workflow(brief(), request(), d, require_requirements=True)
            self.assertEqual(out['status'], 'blocked_requirements'); probe.assert_not_called()

    def test_no_bool_numeric_equivalence(self):
        b = brief(); r = registry(b); r['baseline'][0]['bindings'] = [dict(path='/fields/use/value/child_use', value=1)]
        self.assertFalse(review_requirements(r, b)['consistent'])

    def test_future_ledger_rejected(self):
        b = brief(); r = registry(b); r['baseline'][0]['introduced_revision'] = 3
        with self.assertRaises(ValueError): review_requirements(r, b, 2)

    def test_duplicate_id_rejected(self):
        r = registry(brief()); r['baseline'].append(copy.deepcopy(r['baseline'][0]))
        with self.assertRaises(ValueError): current_requirements(r)

    def test_replacing_registry_drops_history_and_is_rejected(self):
        from requirements_registry import compare_registries
        b=brief();old=registry(b);new=copy.deepcopy(old);new['baseline'][0]['text']='Outra finalidade'
        with self.assertRaisesRegex(ValueError,'histórico'):compare_registries(old,new)

    def test_protected_modify_requires_previous_registry(self):
        p=dict(project_id='DEMO-WORKFLOW',revision=1,parts=[part()])
        req=dict(operation='modify_project',arguments=dict(project=p,expected_revision=1,changes=dict(parts=[part()])))
        with tempfile.TemporaryDirectory() as d,patch('workflow.probe') as probe:
            out=run_workflow(brief(),req,d,requirements=registry(brief()),require_requirements=True)
            self.assertEqual(out['status'],'blocked_requirements');probe.assert_not_called()


def walking_brief():
    b = brief(cls='C'); b['fields']['use']['value']['human_load'] = False
    b['fields']['use_profile'] = dict(status='confirmed', basis='Cenário sintético', value=dict(mode='foot_propelled', user_position='inside', weight_support='ground', floor=False, seat=False, secondary_modes=['stationary'], basis='Pés no chão; carroceria não suporta peso'))
    return b


class UseProfileTests(unittest.TestCase):
    def test_foot_propelled_without_human_weight_support(self): self.assertTrue(validate_brief(walking_brief())['ready_for_detailed_model'])
    def test_foot_propelled_with_floor_rejected(self):
        b = walking_brief(); b['fields']['use_profile']['value']['floor'] = True
        self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_walking_anchored_contradiction(self):
        b = walking_brief(); b['fields']['use']['value']['anchored'] = True
        self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_walking_does_not_exempt_climbing_load(self):
        b = walking_brief(); b['fields']['use']['value']['intended_climbing'] = True
        self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_existing_occupied_brief_still_requires_load(self):
        b = brief(cls='C'); b['fields']['use']['value']['human_load'] = False
        self.assertFalse(validate_brief(b)['ready_for_detailed_model'])
    def test_assumption_is_not_confirmation(self):
        b = walking_brief(); b['fields']['use_profile']['status'] = 'assumption'
        self.assertFalse(validate_brief(b)['ready_for_detailed_model'])


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from project_cli import create_project
        from project_continuity import export_project_package
        cls.temp = tempfile.TemporaryDirectory(); cls.b = brief(); cls.r = registry(cls.b)
        cls.p = create_project(cls.b['project_id'], parts=[part()])
        cls.result = export_project_package(cls.p, cls.b, cls.r, cls.temp.name)

    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()

    def test_offline_source_roundtrip(self):
        from project_continuity import restore_project_session
        restored = restore_project_session(self.result['directory'])
        self.assertEqual(restored['project'], self.p); self.assertEqual(restored['requirements'], self.r)
        self.assertFalse(restored['automatic_memory'])

    def test_static_viewer_never_uploads(self):
        d = Path(self.result['directory']); html = (d / 'abrir-projeto.html').read_text()
        self.assertIn('data:image/png;base64,', html); self.assertNotIn('<script', html)
        self.assertNotIn('<iframe', html); self.assertIn('Import → STEP', html)
        self.assertFalse(self.result['external_upload']); self.assertEqual(self.result['paid_actions'], [])

    def test_input_tampering_rejected_even_with_new_hash(self):
        import shutil
        from project_continuity import audit_project_package, sha, write
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / 'copy'; shutil.copytree(self.result['directory'], d)
            b = json.loads((d / 'brief.json').read_text()); b['fields']['purpose']['value'] = 'Outro uso'; write(d / 'brief.json', b)
            m = json.loads((d / 'manifest.json').read_text()); m['files']['brief.json'] = dict(sha256=sha(d / 'brief.json'), size_bytes=(d / 'brief.json').stat().st_size); m['brief_sha256'] = digest(b); write(d / 'manifest.json', m)
            self.assertFalse(audit_project_package(d)['integrity'])

    def test_byte_exact_existing_step(self):
        from project_continuity import prepare_step_view, sha
        source = Path(self.result['directory']) / 'cad/montagem.step'; before = sha(source)
        with tempfile.TemporaryDirectory() as d:
            result = prepare_step_view(source, d, before, 1)
            self.assertEqual(sha(Path(result['directory']) / 'modelo.step'), before)
            self.assertEqual(sha(source), before); self.assertEqual(result['imported_bodies'], 1)

    def test_wrong_body_count_rejected(self):
        from project_continuity import prepare_step_view
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError, 'contagem'): prepare_step_view(Path(self.result['directory']) / 'cad/montagem.step', d, expected_bodies=2)

    def test_launcher_from_unrelated_directory(self):
        s = Path(__file__).resolve().parents[1] / 'plugin/skills/parametric-cad/scripts/atelie.py'
        if not s.is_file():s=Path(__file__).resolve().parents[2]/'scripts/atelie.py'
        with tempfile.TemporaryDirectory() as d:
            out = subprocess.run([sys.executable, str(s), '--locate'], cwd=d, capture_output=True, text=True)
            self.assertEqual(out.returncode, 0, out.stderr); self.assertTrue(Path(json.loads(out.stdout)['workflow']).is_file())


if __name__ == '__main__': unittest.main()
