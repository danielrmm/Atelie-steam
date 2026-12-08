"""0.9.4 — trilha STEAM da criança, separada do manual técnico.

Cada sessão usa dados reais do projeto (medidas, ângulos, forças da triagem) para uma pergunta, um
experimento seguro e um registro. É proposta pedagógica para o adulto adaptar: não é tarefa obrigatória,
não substitui a análise de riscos e nunca inclui corte, furação, ferramentas elétricas ou ensaio de carga
com a criança."""
from builder_layout import fmt_mm, fmt_dims, angles_in_project, num


def _largest_opening(project):
    best = None
    for p in project['parts']:
        for c in p.get('cutouts') or []:
            xs = [v[0] for v in c]; ys = [v[1] for v in c]; w, h = max(xs) - min(xs), max(ys) - min(ys)
            if best is None or w * h > best[1] * best[2]: best = (p['id'], w, h)
    return best


def build_trail(project, brief, technical=None):
    env = brief['fields']['dimensions_mm']['value']; purpose = brief['fields']['purpose']['value']
    sessions = []
    sessions.append(dict(
        title='O que vamos construir', areas=['Arte', 'Design'],
        objective='Imaginar o objeto pronto e decidir como ele vai parecer antes de cortar qualquer peça.',
        question='Quantos cômodos, janelas e cores a nossa construção vai ter? Para quem ela é?',
        materials='Papel, lápis de cor, a imagem principal do caderno.',
        activity=f'Desenhar a fachada e escolher as cores. O projeto: {purpose}.',
        safety='Atividade livre, sem ferramentas.',
        record='Desenho colado no caderno da família, com a data.',
        project_data='Imagem principal e vista explodida do caderno.'))
    opening = _largest_opening(project)
    sessions.append(dict(
        title='Medir e comparar', areas=['Matemática'],
        objective='Usar a trena, ler milímetros e comparar medidas do desenho com medidas reais.',
        question=(f'A janela da peça {opening[0]} tem {fmt_mm(opening[1])} × {fmt_mm(opening[2])} mm. Quantos dedos cabem na largura? E a sua mão?' if opening
                  else 'Qual é a peça mais comprida do projeto? Quantos palmos ela mede?'),
        materials='Trena, lápis, folha de traçagem do caderno, uma peça já cortada pelo adulto.',
        activity=f'Medir com o adulto uma peça cortada e conferir com a folha de traçagem. A construção inteira cabe em {fmt_dims(env)} mm: marcar esse tamanho no chão com fita crepe.',
        safety='A criança mede peças já cortadas e lixadas; o adulto segura a peça.',
        record='Tabela "medida do desenho × medida real", com a diferença.',
        project_data='Folhas de traçagem (cotas a 0,5 mm).'))
    angles = angles_in_project(project)
    if angles:
        a = str(angles[0]).replace('.', ',')
        sessions.append(dict(
            title='Ângulos de verdade', areas=['Matemática', 'Engenharia'],
            objective='Reconhecer ângulos na construção e entender por que o telhado é inclinado.',
            question=f'O projeto tem cortes a {a}°. Se o ângulo fosse maior, o telhado ficaria mais alto ou mais baixo?',
            materials='Gabarito de ângulo impresso, transferidor, papelão, tesoura sem ponta.',
            activity=f'Recortar dois telhados de papelão (um a {a}° e outro mais inclinado) e comparar a altura. Usar o gabarito para conferir o ângulo marcado pelo adulto.',
            safety='Papelão e tesoura sem ponta; a madeira é cortada só pelo adulto.',
            record='Os dois telhados de papelão e a resposta à pergunta.',
            project_data='Pasta gabaritos/ e seção "Cortes inclinados".'))
    st = (technical or {}).get('stability') or {}
    if st.get('critical_forces'):
        f = {r['direction']: r for r in st['critical_forces']}; weak = st['weakest_direction']; strong = ('-' if weak[0] == '+' else '+') + weak[1]
        scale = 4; box = fmt_dims([x / scale for x in env])
        sessions.append(dict(
            title='Por que as coisas tombam?', areas=['Ciência', 'Engenharia'],
            objective='Descobrir o centro de massa e a base de apoio com uma maquete, antes de mexer no objeto real.',
            question=(f'O cálculo diz que a construção tomba com cerca de {num(f[weak]["force_kgf"])} kgf empurrando no sentido {weak} '
                      f'e precisa de {num(f[strong]["force_kgf"])} kgf no sentido oposto ({strong}). Por que um lado é mais fácil?'),
            materials=f'Caixa de papelão de cerca de {box} mm (escala 1:{scale}), moedas ou arruelas como lastro, fita, régua.',
            activity=('Empurrar a maquete pelo alto, com um dedo, em cada sentido, e anotar qual tomba primeiro. Colar o lastro no fundo, '
                      'perto da frente, e repetir. Depois deslocar o lastro para trás e repetir. Comparar com a previsão.'),
            safety='Só a maquete de papelão. A casa de madeira nunca é empurrada ou escalada pela criança; os ensaios do objeto real são do adulto.',
            record='Previsão, resultado e um desenho mostrando onde ficou o lastro.',
            project_data=f'Anexo técnico: forças críticas por sentido e centro de massa a {fmt_mm(st["center_of_mass_height_mm"])} mm do chão.'))
    sessions.append(dict(
        title='Como as peças ficam juntas', areas=['Engenharia', 'Tecnologia'],
        objective='Comparar formas de unir peças e entender por que algumas uniões são mais fortes.',
        question='Colar uma peça pela face ou pela borda: qual segura mais?',
        materials='Retalhos lixados, cola branca atóxica, pincel, prendedores de roupa.',
        activity='Colar dois pares de retalhos (face com face, e borda com face). No dia seguinte, o adulto tenta separar cada par e a criança observa.',
        safety='Cola atóxica com pincel; o adulto faz o teste de força a distância segura.',
        record='Qual par aguentou mais e por quê (com as palavras da criança).',
        project_data='Manual: alertas de "topo fino" e uniões com sarrafo.'))
    sessions.append(dict(
        title='Acabamento e cuidado', areas=['Arte', 'Tecnologia'],
        objective='Proteger e decorar a construção, entendendo por que lixar e esperar a cura.',
        question='Por que a madeira precisa ser lixada antes de pintar?',
        materials='Lixa 120 em taco, tinta à base d’água própria para brinquedos, pincéis, avental.',
        activity='Lixar no sentido do veio uma peça presa pelo adulto; pintar peças apoiadas; esperar a cura antes de brincar.',
        safety='Lixamento manual, sem lixadeira elétrica; ambiente ventilado; adulto confere farpas e bordas.',
        record='Foto antes e depois e a data em que a tinta curou.',
        project_data='Pendências "antes de usar" do caderno.'))
    return dict(project_id=project['project_id'], revision=project['revision'], sessions=sessions,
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
    flow = [P('Trilha da criança', H), P(title), P('Seis encontros curtos (ou menos) para aprender ciência, tecnologia, engenharia, arte e matemática com a construção. '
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
