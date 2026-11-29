from paineis_livres import *
import tempfile

def run():
    results=[]
    def check(name,fn,invalid=False):
        try:
            fn(); ok=not invalid; detail='executado'
        except ValueError as e: ok=invalid; detail=str(e)
        results.append(dict(name=name,passed=ok,detail=detail))
        assert ok,name
    for name,params in [('nominal',{}),('inclinação menor',{'r':50}),('inclinação maior',{'r':180}),('espessura maior',{'t':21}),('sem beiral',{'o':0}),('mais larga',{'w':600,'d':480,'e':360,'door':200})]:
        check(name,lambda params=params: validate(house(**params)))
    p=panel('Q01','Painel livre',[(0,0),(240,0),(240,110),(210,150),(0,150)],12,holes=[(45,75,15)],cutouts=[[(100,30),(180,30),(180,100),(100,100)]])
    q=panel('Q02','Base inclinada',[(0,0),(100,0),(80,60),(0,60)],10,(300,0,0),(1,0,0),(0,-.6,.8))
    check('perfil livre e rotação 3D',lambda:validate([p,q]))
    with tempfile.TemporaryDirectory() as tmp: check('exportação livre STEP/DXF',lambda:export([p,q],tmp))
    for name,fn in [('espessura negativa',lambda:build(dict(p,thickness=-1))),('autointerseção',lambda:build(dict(p,profile=[(0,0),(100,100),(0,100),(100,0)]))),('furo externo',lambda:build(dict(p,holes=[(0,0,10)]))),('furo tangente',lambda:build(dict(p,holes=[(10,75,10)]))),('furos sobrepostos',lambda:build(dict(p,holes=[(45,75,10),(50,75,10)]))),('recorte sobreposto',lambda:build(dict(p,holes=[(130,50,10)]))),('eixos não ortogonais',lambda:build(dict(p,normal=(1,0,0)))),('IDs duplicados',lambda:validate([p,p])),('interferência',lambda:validate([p,dict(p,id='Q03')])),('altura insuficiente',lambda:house(e=150))]: check(name,fn,True)
    return results
if __name__=='__main__': print(json.dumps(run(),ensure_ascii=False,indent=2))
