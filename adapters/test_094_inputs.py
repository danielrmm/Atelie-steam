"""0.9.4 — entrada de dados: vocabulário de ferramentas, chapa, propostas do agente e vínculos ao CAD."""
import copy,unittest
from pathlib import Path
from project_brief import normalize_tools,validate_brief
from requirements_registry import new_requirements,amend_requirements,confirm_requirements,review_requirements
from construction_design import search_material_catalog
from environment_check import setup_command
from test_workflow import brief

def req(id,origin='user',bindings=None,text='Requisito de teste'):
    return dict(id=id,text=text,origin=origin,status='active',introduced_revision=1,basis='Teste sintético',bindings=bindings or [])
def project(y=150):
    return dict(project_id='DEMO-WORKFLOW',revision=1,parts=[dict(id='P01',name='Base',profile=[[0,0],[100,0],[100,50],[0,50]],thickness=12,origin=[0,y,0],u=[1,0,0],normal=[0,0,1],blank=[100,50,12])])

class Tools(unittest.TestCase):
    def test_aliases(self):
        r=normalize_tools(['serra tico-tico','Furadeira/Parafusadeira','grampos de aperto rápido','martelo','régua guia'])
        self.assertEqual(r['tools'],['serra','furadeira','parafusadeira','grampos','régua-guia']);self.assertEqual(r['unknown'],['martelo'])
    def test_unknown_tool_not_blocking(self):
        b=brief();b['fields']['tools']['value']=['serra tico-tico','martelo'];r=validate_brief(b)
        self.assertTrue(r['ready_for_detailed_model']);self.assertEqual(r['tools_normalized']['tools'],['serra'])
        self.assertTrue(any('martelo' in x for x in r['optional_pending']))

class Sheet(unittest.TestCase):
    def test_floor_object_needs_sheet(self):
        b=brief(cls='B');self.assertTrue(validate_brief(b)['ready_for_detailed_model'])
        del b['fields']['sheet'];r=validate_brief(b);self.assertFalse(r['ready_for_detailed_model']);self.assertTrue(any(i.startswith('requisito não resolvido: stock') for i in r['issues']))
    def test_table_object_does_not(self):self.assertTrue(validate_brief(brief(cls='A'))['ready_for_detailed_model'])
    def test_invalid_sheet(self):
        b=brief(cls='B');b['fields']['sheet']['value']['thickness_status']='talvez';self.assertRaises(ValueError,validate_brief,b)
    def test_nominal_thickness_flagged(self):
        self.assertTrue(any('medir a espessura' in x for x in validate_brief(brief(cls='B'))['optional_pending']))
    def test_catalog_has_plywood_formats(self):
        rows=search_material_catalog(kind='sheet',material='compensado',thickness_mm=12)
        formats={tuple(x['nominal_mm'][:2]) for x in rows['items']} if isinstance(rows,dict) else {tuple(x['nominal_mm'][:2]) for x in rows}
        self.assertTrue({(2200,1600),(2440,1220)}<=formats)

class Proposals(unittest.TestCase):
    def test_proposal_listed_and_confirmed(self):
        b=brief();r=new_requirements('DEMO-WORKFLOW',[req('USE'),req('HEIGHT','proposal',text='Pé-direito livre de 360 mm (proposta)')])
        self.assertEqual(review_requirements(r,b)['unconfirmed_proposals'],['HEIGHT: Pé-direito livre de 360 mm (proposta)'])
        c=confirm_requirements(r,1,1,{'HEIGHT':'Usuário: "pode ser 360 mm"'})
        self.assertEqual(review_requirements(c,b)['unconfirmed_proposals'],[])
        self.assertEqual([x['origin'] for x in review_requirements(c,b)['entries'] if x['id']=='HEIGHT'],['user'])
    def test_promotion_needs_evidence(self):
        r=new_requirements('DEMO-WORKFLOW',[req('HEIGHT','proposal')]);x=dict(req('HEIGHT','user'))
        self.assertRaises(ValueError,amend_requirements,r,1,1,[x])
        self.assertRaises(ValueError,confirm_requirements,new_requirements('DEMO-WORKFLOW',[req('USE')]),1,1,{'USE':'sim'})
    def test_user_cannot_be_downgraded(self):
        r=new_requirements('DEMO-WORKFLOW',[req('USE')]);self.assertRaises(ValueError,amend_requirements,r,1,1,[req('USE','proposal')],{'USE':'x'})
    def test_proposal_change_without_evidence(self):
        r=new_requirements('DEMO-WORKFLOW',[req('HEIGHT','proposal')]);a=amend_requirements(r,1,1,[req('HEIGHT','proposal',text='Pé-direito 350 mm')])
        self.assertEqual(a['version'],2)

class ProjectBindings(unittest.TestCase):
    def test_geometry_binding(self):
        b=brief();r=new_requirements('DEMO-WORKFLOW',[req('QUINTAL',bindings=[dict(path='/project/parts/P01/origin/1',value=150)])])
        self.assertTrue(review_requirements(r,b,1,project(150))['consistent'])
        bad=review_requirements(r,b,1,project(110));self.assertFalse(bad['consistent']);self.assertIn('QUINTAL: brief contradiz /project/parts/P01/origin/1',bad['issues'])
        self.assertEqual(review_requirements(r,b)['unchecked_project_bindings'],['QUINTAL: /project/parts/P01/origin/1'])
    def test_invalid_path(self):
        self.assertRaises(ValueError,new_requirements,'DEMO-WORKFLOW',[req('X',bindings=[dict(path='/project/qualquer',value=1)])])

class Environment(unittest.TestCase):
    def test_setup_command_points_to_script(self):
        cmd=setup_command();self.assertIn('setup_env.sh',cmd);self.assertTrue(Path(cmd.split('"')[1]).is_file())

class Skills(unittest.TestCase):
    ROOT=Path(__file__).resolve().parents[1]
    def test_skills_are_current_state(self):
        files=sorted((self.ROOT/'plugin/skills').glob('*/SKILL.md'));self.assertEqual(len(files),13)
        total=sum(len(f.read_text(encoding='utf-8')) for f in files);old=sum(len(f.read_text(encoding='utf-8')) for f in (self.ROOT/'docs/historico/skills-0.9.3').glob('*.md'))
        self.assertLess(total,0.4*old)
        for f in files:
            t=f.read_text(encoding='utf-8');self.assertTrue(t.startswith('---\nname: '+f.parent.name+'\n'),f)
            self.assertNotIn('ChatGPT é a interface principal',t)
    def test_skill_paths_exist(self):
        import re
        R=self.ROOT;missing=[]
        for f in (R/'plugin/skills').glob('*/SKILL.md'):
            for m in re.findall(r'`([^`\s]+\.(?:md|py|json|sh))`',f.read_text(encoding='utf-8')):
                if m.startswith('../../references/'):t=R/'plugin/references'/m[len('../../references/'):]
                elif m.startswith('../parametric-cad/engine/'):t=R/m[len('../parametric-cad/engine/'):]
                elif m.startswith('engine/'):t=R/m[len('engine/'):]
                elif m.startswith('../parametric-cad/scripts/'):t=R/'plugin/skills/parametric-cad/scripts'/m[len('../parametric-cad/scripts/'):]
                elif m.startswith('scripts/'):t=R/'plugin/skills/parametric-cad'/m
                elif '/' not in m:continue
                else:t=R/m
                if not t.exists():missing.append(f'{f.parent.name}: {m}')
        self.assertEqual(missing,[])
    def test_agents_host_agnostic(self):self.assertNotIn('ChatGPT é a interface principal',(self.ROOT/'AGENTS.md').read_text(encoding='utf-8'))
if __name__=='__main__':unittest.main()
