"""Generic toy counter benchmark, no production approval."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adapters'))
from project_cli import dispatch
from paineis_livres import panel
from PIL import Image,ImageDraw,ImageFont

def rect(w,h):return [(0,0),(w,0),(w,h),(0,h)]
PROFILES=[[(0,0),(450,0),(450,650),(0,650)],[(0,0),(450,0),(450,610),(420,650),(185,650),(150,610),(115,450),(0,430)],[(0,0),(450,0),(450,600),(390,650),(60,650),(0,600)]]
OPEN=[(205,460),(405,460),(405,600),(205,600)]
def make():
    prof=PROFILES[1]
    def box(id,name,x,y,z,w,d,h):return panel(id,name,rect(w,d),h,(x,y,z),blank=[max(w,d,h),sorted([w,d,h])[1],min(w,d,h)])
    return [panel('P01','Lateral esquerda',prof,15,(0,0,0),(0,1,0),(1,0,0),cutouts=[OPEN],blank=[450,650,15]),panel('P02','Lateral direita',prof,15,(735,0,0),(0,1,0),(1,0,0),cutouts=[OPEN],blank=[450,650,15]),box('P03','Bancada',15,0,415,720,450,15),box('P04','Prateleira',15,15,110,720,435,15),panel('P05','Fachada',rect(720,415),15,(15,15,0),(1,0,0),(0,-1,0),blank=[720,415,15]),box('S01','Travessa inferior posterior',15,420,0,720,30,30),box('S02','Travessa superior',15,370,620,720,30,30),box('S03','Travessa sob bancada',15,15,385,720,30,30),box('S04','Travessa sob prateleira',15,420,80,720,30,30)]
def concepts():
    b=dict(function='Balcão de brincar inspirado em veículo',constraints=['duas laterais recortadas','quatro travessas','sem rodas funcionais','medidas preliminares'],identity=['silhueta de veículo','janela','bancada aberta'],pending=['fixações','estabilidade','bordas','ergonomia'])
    def c(id,name,form,layout,features,tradeoff):return dict(id=id,name=name,form=form,layout=layout,features=features,fabrication=['corte de chapas'],risks=['estabilidade e fixações pendentes'],tradeoff=tradeoff)
    return dispatch(dict(operation='review_concepts',arguments=dict(brief=b,concepts=[c('A','Balcão','retângulo','abertura superior',['bancada'],'simples, identidade fraca'),c('B','Veículo','capô baixo e cabine alta com recorte','atendimento e acesso traseiro',['silhueta recortada','janela lateral','bancada','travessas','rodas futuras'],'mais recortes, identidade de veículo'),c('C','Quiosque','teto chanfrado simétrico','abertura ampla sob cobertura',['cobertura'],'temático, menos parecido com veículo')],selected='B')),'.')
def concept_board(out):
    im=Image.new('RGB',(1440,560),'#f7f6f2');d=ImageDraw.Draw(im);f=lambda n:ImageFont.truetype('DejaVuSans.ttf',n)
    d.text((36,22),'Três direções de forma',font=f(36),fill='#254346');d.text((36,70),'Estudos de silhueta • sem escala de fabricação',font=f(20),fill='#586966')
    for i,(profile,title,sub) in enumerate(zip(PROFILES,['A · Balcão','B · Veículo','C · Quiosque'],['Poucos cortes, forma genérica','Capô baixo, cabine alta, janela','Cobertura simétrica, mais aberto'])):
        ox=36+470*i;d.rounded_rectangle((ox,112,ox+430,532),radius=12,fill='white',outline='#c7cfca',width=2);scale=.48;pts=[(ox+100+x*scale,455-z*scale) for x,z in profile];d.polygon(pts,fill=['#d7c5a8','#81b8a9','#bdc9d4'][i],outline='#385d59',width=3)
        if i==1:d.polygon([(ox+100+x*scale,455-z*scale) for x,z in OPEN],fill='white',outline='#385d59',width=2)
        d.text((ox+15,465),title,font=f(24),fill='#254346');d.text((ox+15,500),sub,font=f(16),fill='#526565')
    im.save(out)
def main(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True);p=dispatch(dict(operation='create_project',arguments=dict(project_id='DEMO-VEICULO',parts=make())),root);r=concepts();features=[dict(feature=a,parts=b,status=c,reason=d) for a,b,c,d in [('silhueta recortada',['P01','P02'],'modeled','perfis poligonais'),('janela lateral',['P01','P02'],'modeled','recorte passante'),('bancada',['P03'],'modeled','superfície horizontal'),('travessas',['S01','S02','S03','S04'],'modeled','quatro sólidos'),('rodas futuras',[],'pending','fora do escopo')]]
    result={}
    for op,args in [('verify_project',{'project':p}),('link_concept',{'project':p,'review':r,'features':features}),('export_project',{'project':p}),('render_model',{'project':p}),('render_solid',{'project':p,'explosion':{'P01':[-150,0,0],'P02':[150,0,0],'P03':[0,0,150],'P04':[0,100,35],'P05':[0,-150,0],'S01':[0,180,-135],'S02':[0,80,80],'S03':[0,-70,60],'S04':[0,160,110]},'highlight':['P03','S03']})]:result[op]=dispatch(dict(operation=op,arguments=args),root)
    (root/'projeto.json').write_text(json.dumps(p,ensure_ascii=False,indent=2));(root/'resultado.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));concept_board(root/'conceitos.png')
    print(json.dumps(result['verify_project'],ensure_ascii=False));print(result['render_solid']['backend'],result['render_solid']['glb'])
if __name__=='__main__':main(sys.argv[1])
