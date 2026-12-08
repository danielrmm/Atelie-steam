"""0.9.4 — trilha STEAM da criança, separada do manual técnico.

Cada sessão usa dados reais do projeto (medidas, ângulos, forças da triagem) para uma pergunta, um
experimento seguro e um registro. É proposta pedagógica para o adulto adaptar: não é tarefa obrigatória,
não substitui a análise de riscos e nunca inclui corte, furação, ferramentas elétricas ou ensaio de carga
com a criança."""
import math
from builder_layout import fmt_mm, fmt_dims, angles_in_project, num


def _largest_opening(project):
    best = None
    for p in project['parts']:
        for c in p.get('cutouts') or []:
            xs = [v[0] for v in c]; ys = [v[1] for v in c]; w, h = max(xs) - min(xs), max(ys) - min(ys)
            if best is None or w * h > best[1] * best[2]: best = (p['id'], w, h)
    return best


def _circle_diameter(profile, tol=0.03):
    """Diâmetro se o perfil for (aproximadamente) um círculo; senão None."""
    if len(profile) < 12: return None
    cx = sum(v[0] for v in profile) / len(profile); cy = sum(v[1] for v in profile) / len(profile)
    r = [math.hypot(v[0] - cx, v[1] - cy) for v in profile]; m = sum(r) / len(r)
    return 2 * m if m > 0 and max(abs(x - m) for x in r) <= tol * m else None


def features(project, brief, technical=None):
    """Características do projeto que viram oportunidades de aprendizagem. Nada aqui depende do tipo de objeto."""
    parts = project['parts']
    longest = max(parts, key=lambda p: max(p.get('blank') or [0]))
    circles = [(p['id'], d) for p in parts for d in [_circle_diameter(p['profile'])] if d]
    holes = [(p['id'], 2 * h[2]) for p in parts for h in (p.get('holes') or [])]
    wheels = [c for c in project.get('components') or [] if c['kind'] == 'wheel']
    # Rodas modeladas como peças: círculo com furo central (eixo).
    wheel_like = [p['id'] for p in parts for d in [_circle_diameter(p['profile'])] if d and any(abs(h[0] - (min(v[0] for v in p['profile']) + d / 2)) < d * 0.05 for h in (p.get('holes') or []))]
    mode = ((brief['fields'].get('use_profile') or {}).get('value') or {}).get('mode')
    st = (technical or {}).get('stability') or {}
    return dict(envelope=brief['fields']['dimensions_mm']['value'], purpose=brief['fields']['purpose']['value'], parts=len(parts),
                longest=(longest['id'], longest['name'], max(longest.get('blank') or [0])), opening=_largest_opening(project),
                angles=angles_in_project(project), circles=circles, holes=holes, wheels=wheels,
                mobile=bool(wheels) or len(wheel_like) >= 3 or mode in ('pushed', 'foot_propelled', 'ride_on'), wheel_like=wheel_like, stability=st if st.get('critical_forces') else None)


def build_trail(project, brief, technical=None):
    f = features(project, brief, technical); sessions = []
    sessions.append(dict(
        title='Da ideia ao desenho', areas=['Arte', 'Design'],
        objective='Imaginar o objeto pronto e decidir como ele vai parecer antes de cortar qualquer peça.',
        question='Para que serve a nossa construção, quem vai usar e como ela vai parecer (forma, cores, detalhes)?',
        materials='Papel, lápis de cor, a imagem principal do caderno.',
        activity=f'Desenhar o objeto e escolher cores e detalhes. O projeto: {f["purpose"]}.',
        safety='Atividade livre, sem ferramentas.',
        record='Desenho colado no caderno da família, com a data.',
        project_data='Imagem principal e vista explodida do caderno.'))
    pid, pname, plen = f['longest']; op = f['opening']
    sessions.append(dict(
        title='Medir e comparar', areas=['Matemática'],
        objective='Usar a trena, ler milímetros e comparar medidas do desenho com medidas reais.',
        question=(f'A abertura da peça {op[0]} tem {fmt_mm(op[1])} × {fmt_mm(op[2])} mm. Quantos dedos cabem na largura? E a sua mão?' if op
                  else f'A peça mais comprida ({pid}, {pname}) mede {fmt_mm(plen)} mm. Quantos palmos ela tem? E quantos lápis?'),
        materials='Trena, lápis, folha de traçagem do caderno, uma peça já cortada pelo adulto.',
        activity=f'Medir com o adulto uma peça cortada e conferir com a folha de traçagem. O objeto inteiro cabe em {fmt_dims(f["envelope"])} mm: marcar esse tamanho no chão com fita crepe.',
        safety='A criança mede peças já cortadas e lixadas; o adulto segura a peça.',
        record='Tabela "medida do desenho × medida real", com a diferença.',
        project_data=f'Folhas de traçagem (cotas a 0,5 mm); {f["parts"]} peças.'))
    if f['circles'] or f['holes']:
        cid, d = (f['circles'] or f['holes'])[0]; turns = 1000 / (math.pi * d)
        sessions.append(dict(
            title='Círculos e voltas', areas=['Matemática', 'Ciência'],
            objective='Relacionar diâmetro e contorno do círculo (π) com uma peça real do projeto.',
            question=f'A peça {cid} tem um círculo de {fmt_mm(d)} mm de diâmetro. Quanto mede o contorno? ' + (f'Quantas voltas a roda dá para andar 1 metro (cerca de {num(turns)})?' if f['mobile'] else 'Quantas vezes o diâmetro cabe no contorno?'),
            materials='Barbante, trena, tampas e pratos redondos, a peça ou o molde 1:1.',
            activity='Contornar o círculo com barbante, esticar e medir; dividir pelo diâmetro. Repetir com tampas de vários tamanhos e comparar os resultados.',
            safety='Peças já cortadas e lixadas; o adulto faz os furos.',
            record='Tabela diâmetro × contorno × divisão (o número que sempre se repete).',
            project_data='Moldes 1:1 e folhas de traçagem.'))
    if f['angles']:
        a = str(f['angles'][0]).replace('.', ',')
        sessions.append(dict(
            title='Ângulos de verdade', areas=['Matemática', 'Engenharia'],
            objective='Reconhecer ângulos na construção e entender como mudam a forma do objeto.',
            question=f'O projeto tem um corte inclinado de {a}°. Se o ângulo fosse maior, a peça ficaria mais alta ou mais baixa? Mais comprida ou mais curta?',
            materials='Gabarito de ângulo impresso, transferidor, papelão, tesoura sem ponta.',
            activity=f'Recortar em papelão a peça inclinada com {a}° e com um ângulo maior, e comparar. Usar o gabarito para conferir o ângulo marcado pelo adulto.',
            safety='Papelão e tesoura sem ponta; a madeira é cortada só pelo adulto.',
            record='As duas peças de papelão e a resposta à pergunta.',
            project_data='Pasta gabaritos/ e seção "Cortes inclinados".'))
    st = f['stability']
    if st:
        pt = st.get('weakest_point'); rows = {r['direction']: r for r in st['critical_forces'] if r.get('point', pt) == pt}
        weak = st['weakest_direction']; opp = ('-' if weak[0] == '+' else '+') + weak[1]
        scale = 4; box = fmt_dims([x / scale for x in f['envelope']])
        sessions.append(dict(
            title='Por que as coisas tombam?', areas=['Ciência', 'Engenharia'],
            objective='Descobrir o centro de massa e a base de apoio com uma maquete, antes de mexer no objeto real.',
            question=(f'O cálculo diz que o objeto tomba com cerca de {num(rows[weak]["force_kgf"])} kgf empurrando no sentido {weak} '
                      f'e precisa de {num(rows[opp]["force_kgf"])} kgf no sentido oposto ({opp}). '
                      + ('Por que um lado é mais fácil?' if rows[opp]['force_kgf'] > 1.1 * rows[weak]['force_kgf']
                         else 'Por que os dois lados dão quase o mesmo? O que mudaria se o peso ficasse mais para um lado?')),
            materials=f'Caixa de papelão de cerca de {box} mm (escala 1:{scale}), moedas ou arruelas como peso, fita, régua.',
            activity=('Empurrar a maquete pelo alto, com um dedo, em cada sentido, e anotar qual tomba primeiro. Colar o peso embaixo, '
                      'de um lado, e repetir; depois do outro lado. Comparar com a previsão.'),
            safety='Só a maquete de papelão. O objeto real não é empurrado nem escalado pela criança; os ensaios dele são do adulto.',
            record='Previsão, resultado e um desenho mostrando onde ficou o peso.',
            project_data=f'Anexo técnico: forças críticas por sentido e centro de massa a {fmt_mm(st["center_of_mass_height_mm"])} mm do chão.'))
    if f['mobile']:
        sessions.append(dict(
            title='Força e movimento', areas=['Ciência', 'Tecnologia'],
            objective='Observar como superfície, inclinação e peso mudam o movimento de algo com rodas.',
            question='Em qual chão um carrinho anda mais longe: piso liso, tapete ou grama? E numa rampa mais inclinada?',
            materials='Um carrinho de brinquedo, uma tábua como rampa, livros para mudar a altura, trena.',
            activity='Soltar o carrinho da mesma altura em superfícies diferentes e medir até onde vai. Depois mudar a inclinação da rampa.',
            safety='Brinquedo pequeno e rampa baixa; o objeto do projeto só é testado pelo adulto, sem a criança em cima.',
            record='Tabela superfície × distância e altura da rampa × distância.',
            project_data='Rodas e uso do objeto descritos no brief.'))
    if f['parts'] > 1:
        sessions.append(dict(
            title='Como as peças ficam juntas', areas=['Engenharia', 'Tecnologia'],
            objective='Comparar formas de unir peças e entender por que algumas uniões são mais fortes.',
            question='Colar uma peça pela face ou pela borda: qual segura mais?',
            materials='Retalhos lixados, cola branca atóxica, pincel, prendedores de roupa.',
            activity='Colar dois pares de retalhos (face com face, e borda com face). No dia seguinte, o adulto tenta separar cada par e a criança observa.',
            safety='Cola atóxica com pincel; o adulto faz o teste de força a distância segura.',
            record='Qual par aguentou mais e por quê (com as palavras da criança).',
            project_data='Manual: uniões do projeto e alertas de "topo fino".'))
    sessions.append(dict(
        title='Acabamento e cuidado', areas=['Arte', 'Tecnologia'],
        objective='Proteger e decorar a construção, entendendo por que lixar e esperar a cura.',
        question='Por que a madeira precisa ser lixada antes de pintar? O que acontece se a tinta não secar?',
        materials='Lixa 120 em taco, tinta à base d’água própria para brinquedos, pincéis, avental.',
        activity='Lixar no sentido do veio uma peça presa pelo adulto; pintar peças apoiadas; esperar a cura antes de usar.',
        safety='Lixamento manual, sem lixadeira elétrica; ambiente ventilado; adulto confere farpas e bordas.',
        record='Foto antes e depois e a data em que a tinta curou.',
        project_data='Pendências "antes de usar" do caderno.'))
    return dict(project_id=project['project_id'], revision=project['revision'], features={k: v for k, v in f.items() if k != 'stability'}, sessions=sessions,
                limitations=['Proposta pedagógica livre, sem alinhamento curricular declarado; o adulto adapta à criança.',
                             'Atividades com maquete não validam o objeto real; os números vêm de triagem estática, não de ensaio.'])


def export_trail_pdf(trail, path, title):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.colors import HexColor
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether
    from html import escape
    ink = HexColor('#193e3c')
    H = ParagraphStyle('h', fontName='Helvetica-Bold', fontSize=20, leading=24, textColor=ink, spaceAfter=10)
    S = ParagraphStyle('s', fontName='Helvetica-Bold', fontSize=13, leading=16, textColor=ink, spaceBefore=12, spaceAfter=4)
    B = ParagraphStyle('b', fontName='Helvetica', fontSize=10, leading=14, spaceAfter=3)
    L = ParagraphStyle('l', parent=B, fontName='Helvetica-Bold', textColor=HexColor('#2f5b55'))
    P = lambda t, st=B: Paragraph(escape(str(t)), st)
    flow = [P('Trilha da criança', H), P(title), P('Encontros curtos para aprender ciência, tecnologia, engenharia, arte e matemática com a construção. '
            'Use a ordem que fizer sentido; nenhuma atividade é obrigatória. Corte, furação e testes de força do objeto real são sempre do adulto.')]
    labels = [('Objetivo', 'objective'), ('Pergunta', 'question'), ('Materiais', 'materials'), ('Atividade', 'activity'),
              ('Segurança', 'safety'), ('Registro', 'record'), ('Dados do projeto', 'project_data')]
    for i, s in enumerate(trail['sessions'], 1):
        block = [P(f"{i}. {s['title']} — {' · '.join(s['areas'])}", S)]
        for lab, key in labels: block += [P(lab, L), P(s[key])]
        flow.append(KeepTogether(block))
    flow += [Spacer(1, 10)] + [P(x, ParagraphStyle('lim', parent=B, fontSize=8, leading=10, textColor=HexColor('#52645f'))) for x in trail['limitations']]
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=48, rightMargin=48, topMargin=48, bottomMargin=48, title='Trilha da criança')
    doc.build(flow)
    return str(path)
