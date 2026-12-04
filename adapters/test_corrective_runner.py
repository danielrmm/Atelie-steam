import copy
import unittest
from corrective_demo import fixture, proposed_construction, CONTEXT
from corrective_runner import run_corrective_plan
from project_cli import create_project, modify_project


class CorrectiveTests(unittest.TestCase):
    def inputs(self):
        b, parts, t, c = fixture(); p = create_project(b['project_id'], parts=parts)
        initial = dict(project=p, construction=c, technical=t)
        changed = copy.deepcopy(parts); changed[-1]['origin'][2] = 76
        q = modify_project(p, 1, dict(parts=changed)); nt = copy.deepcopy(t)
        nt['transfers'] += [dict(**{'from': 'TOP', 'to': pid}, basis='Contato nominal simulado') for pid in ('L', 'R')]
        attempt = dict(changes=dict(parts=changed), construction=proposed_construction(q, c), technical=nt, rationale='Reposicionar teto sobre as laterais')
        alternatives = [dict(id='OPT' + str(i), description='Alternativa de estudo ' + str(i), benefit='Rever o caminho de carga', tradeoff='Geometria e materiais precisam de nova avaliação', basis='Hipótese não dimensionada') for i in (1, 2)]
        return b, initial, attempt, alternatives

    def test_executes_geometry_and_recalculation(self):
        b, initial, attempt, options = self.inputs()
        result = run_corrective_plan(b, initial, [attempt], CONTEXT, options)
        self.assertEqual(result['status'], 'targets_met_physical_pending'); self.assertTrue(result['computational_targets_met'])
        self.assertEqual(result['current']['project']['parts'][-1]['origin'][2], 76)
        self.assertTrue(result['remaining_blockers']); self.assertFalse(result['project_resolved']); self.assertFalse(result['fabrication_released'])

    def test_failed_redesign_returns_options_with_original_failure(self):
        b, initial, attempt, options = self.inputs()
        attempts = []
        for i in range(3):
            p = copy.deepcopy(initial['project']['parts']); p[-1]['origin'][2] -= (i + 1) * .1
            attempts.append(dict(changes=dict(parts=p), construction=initial['construction'], technical=initial['technical'], rationale='Tentativa sintética com apoio ainda ausente'))
        result = run_corrective_plan(b, initial, attempts, CONTEXT, options)
        self.assertEqual(len(result['attempts']), 3); self.assertEqual(result['alternatives'], options)
        self.assertEqual(result['status'], 'choose_alternative'); self.assertEqual(result['baseline']['technical']['load_paths']['parts_without_path'], ['TOP'])

    def test_no_op_not_counted_as_redesign(self):
        b, initial, attempt, options = self.inputs(); attempt['changes']['parts'] = initial['project']['parts']
        with self.assertRaisesRegex(ValueError, 'geometria'): run_corrective_plan(b, initial, [attempt], CONTEXT, options)

    def test_reducing_margin_rejected(self):
        b, initial, attempt, options = self.inputs(); initial['technical']['min_margin_mm'] = 1; attempt['technical']['min_margin_mm'] = 0
        with self.assertRaisesRegex(ValueError, 'margem'): run_corrective_plan(b, initial, [attempt], CONTEXT, options)

    def test_changed_load_rejected(self):
        b, initial, attempt, options = self.inputs(); attempt['technical']['load_cases'][1]['forces'][0]['force_N'][1] = -.5
        with self.assertRaisesRegex(ValueError, 'base de análise'): run_corrective_plan(b, initial, [attempt], CONTEXT, options)

    def test_at_most_three_attempts(self):
        b, initial, attempt, options = self.inputs()
        with self.assertRaises(ValueError): run_corrective_plan(b, initial, [attempt] * 4, CONTEXT, options)


if __name__ == '__main__': unittest.main()
