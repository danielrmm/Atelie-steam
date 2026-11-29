"""Testes de regressão; não são ensaios físicos."""
import copy,json,sys
from pathlib import Path
from componentes import DEFAULT,joint,panel,gears,gear_profile
import math
from shapely.affinity import rotate,translate
from shapely.geometry import Polygon

def run():
    tests=[]
    def test(name,func,invalid=False):
        try:
            result=func()
            if invalid: raise AssertionError('Não rejeitou parâmetro inválido')
            assert result is not False
            tests.append({'teste':name,'status':'passou'})
        except ValueError as ex:
            if not invalid: raise
            tests.append({'teste':name,'status':'passou','rejeicao':str(ex)})
    for kind in ('topo','rasgo','rebaixo'):
        for t,d,c in [(18,6,.3),(12,4,.15),(24,8,.5)]:
            p=DEFAULT['joint']|{'t':t,'depth':d,'clearance':c}
            test(f'{kind} espessura {t}',lambda p=p,kind=kind:joint(p,kind)[2]['interferencia_mm3']==0)
    test('rasgo igual à espessura',lambda:joint(DEFAULT['joint']|{'depth':18},'rasgo'),True)
    test('folga negativa',lambda:joint(DEFAULT['joint']|{'clearance':-1},'rebaixo'),True)
    test('rasgo fora da altura',lambda:joint(DEFAULT['joint']|{'z':115},'rasgo'),True)
    test('painel nominal',lambda:panel(DEFAULT['panel'])[2]['furos']==5)
    test('painel alterado',lambda:panel(DEFAULT['panel']|{'opening':60,'w':180,'h':140,'t':8})[2]['furos']==5)
    test('abertura fora do painel',lambda:panel(DEFAULT['panel']|{'opening':165}),True)
    test('furo próximo da borda',lambda:panel(DEFAULT['panel']|{'margin':1}),True)
    test('furos cruzados',lambda:panel(DEFAULT['panel']|{'opening':155,'margin':75}),True)
    # variações de perfil, sem custo de BREP completo
    for z1,z2,m in [(20,40,2),(18,36,1.5),(24,36,3),(30,30,2)]:
        def profile_test(z1=z1,z2=z2,m=m):
            a=math.radians(20);_,p1,r1=gear_profile(m,z1,a,.1*m);_,p2,r2=gear_profile(m,z2,a,.1*m)
            center=m*(z1+z2)/2;phase=math.pi-math.pi/z2
            max_overlap=0
            for i in range(25):
                theta=2*math.pi/z1*i/24
                A=rotate(p1,theta,origin=(0,0),use_radians=True)
                B=translate(rotate(p2,phase-theta*z1/z2,origin=(0,0),use_radians=True),center,0)
                max_overlap=max(max_overlap,A.intersection(B).area)
            assert max_overlap<1e-6, max_overlap
            return True
        test(f'perfil {z1}/{z2} módulo {m}',profile_test)
    test('dentes abaixo do limite',lambda:gears(DEFAULT['gear']|{'z1':10}),True)
    test('furo compromete raiz',lambda:gears(DEFAULT['gear']|{'bore':50}),True)
    test('módulo zero',lambda:gears(DEFAULT['gear']|{'m':0}),True)
    return tests
if __name__=='__main__':
    tests=run();Path(sys.argv[1]).write_text(json.dumps({'total':len(tests),'aprovados':len(tests),'casos':tests},ensure_ascii=False,indent=2));print(len(tests),'testes aprovados')
