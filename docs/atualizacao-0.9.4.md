# Atualização 0.9.4 — entrega construível para iniciante

Origem: revisão crítica do caso sintético "casa de boneca sobrado R003" (dez/2026). Objetivo: um caderno
que um adulto iniciante e uma criança consigam seguir do corte ao acabamento, sem prometer resistência.

## Fase A — instruções, ambiente e entrada de dados

### Instruções
- Os SKILL.md passam a descrever o estado atual, sem seções empilhadas por versão. O texto anterior está
  em `docs/historico/skills-0.9.3/` e o AGENTS.md anterior em `docs/historico/AGENTS-0.9.3.md`.
- Regras transversais em `plugin/references/regras-comuns.md`. O plugin é agnóstico de host.

### Ambiente
- `tools/setup_env.sh [venv]` cria o ambiente isolado e confere as importações. O pacote leva o script em
  `skills/parametric-cad/engine/tools/`. O preflight, quando falta um módulo, devolve o comando exato.

### Brief
- `normalize_tools(values)` converte nomes livres no vocabulário canônico (`TOOLS`): "serra tico-tico" →
  `serra`; "furadeira/parafusadeira" → `furadeira`, `parafusadeira`. Nomes desconhecidos não bloqueiam,
  mas aparecem em `optional_pending` e não contam para os métodos de união. `review_connections` e
  `review_construction` usam a lista normalizada.
- Campo `sheet` obrigatório para classes B e C:
  `{material, format_mm: [C, L], thickness_mm, thickness_status: measured|nominal_to_measure, source}`.
  Espessura nominal gera lembrete de medir antes de cortar.
- Catálogo: formatos de compensado 12 mm 2200 × 1600 (naval) e 2440 × 1220 (multilaminado), com fonte e
  disponibilidade não confirmada.

### Requisitos
- Origem `proposal`: valor proposto pelo agente. Pode ser ajustado sem evidência, mas aparece em
  `unconfirmed_proposals` até ser confirmado com `confirm_requirements(registry, expected_version,
  project_revision, {id: frase do usuário})`, que o promove a `user`. Rebaixar `user` é recusado.
- Vínculos a parâmetros do CAD: `/project/parts/<ID>/<origin|u|normal|thickness|blank|profile>[/i[/j]]`.
  São conferidos quando há projeto; `create_project`/`modify_project` conferem o resultado e bloqueiam
  (`blocked_requirement_conflict`) se a nova geometria contradiz um requisito.

## Fase B — estabilidade e regras de marcenaria

### Estabilidade (`stability_data`, `review_technical`)
- `critical_forces`: força horizontal no ponto mais alto, na vertical do centro de massa, que leva o
  centro de pressão à borda do polígono de apoio, em +X, −X, +Y e −Y (N e kgf), mais `weakest_direction`.
  É indicador comparativo de corpo rígido, não capacidade nem limite seguro.
- `center_of_mass_height_mm` e `potential_energy_J` (m·g·h do centro de massa): consequência de queda.
- `friction={mu, basis}` (opcional, 0 < mu ≤ 1,5): cada caso com força horizontal informa `slides`; o
  bloco `sliding` diz, por sentido, se o objeto escorrega ou tomba primeiro. Sem atrito, o aviso
  `sliding_not_checked` permanece. Casos que escorregam viram bloqueio.
- Caso de referência sintético `examples/casa-boneca-sobrado-r003.json`: 62,8 N (−Y), 38,4 N (+Y),
  89,9 N (±X), centro de massa a 331 mm, 75,7 J — coerente com o cálculo manual da revisão (±5%).

### Componentes que não são madeira (`components`)
- Lista opcional no projeto: `{id, name, kind: ballast|foot|hardware|other, mass_kg, center_mm, box_mm,
  attached_to, basis, status}`. Validados contra IDs e envelope das peças; entram na massa e no centro de
  massa, aparecem como caixas cinza no `render_solid` (podem ser deslocados no explodido) e em
  `componentes.csv` no `export_project`. `modify_project` aceita `components` sozinho ou com `parts`.

### Uniões
- `planar_contacts` informa `contact_type` por peça (`face`, `edge`, `oblique`, `section`) e a normal.
- `review_connections`: parafuso ou cola em topo de chapa ≤ 15 mm gera alerta `face_edge_thin` com a
  alternativa de sarrafo; lista `thin_edge_alerts`.
- `propose_connection_methods`: em contatos de topo fino, `cleat` vem primeiro; saída `thin_edge_contacts`
  e `fit_on_assembly` (peças cujo topo encosta em faces de dois painéis opostos, com os pares e o eixo).
- Não implementado nesta rodada: predefinição de uniões que leve a M3 sem especificação manual. M3 exige
  sarrafos modelados (`model_connections`) e ferragens modeladas (`model_hardware`); a geração automática
  de sarrafos fica para a próxima rodada.

## Fase C — documentos para iniciante

Módulo novo `adapters/builder_layout.py` (camada editorial; não altera geometria nem decisões).

### Caderno do construtor
- "O que falta resolver": pendências agrupadas pelo texto (ex.: 28 uniões com "Especificar parafuso e
  pré-furo" viram uma linha) e separadas em *antes de comprar*, *antes de cortar* e *antes de usar*, com
  caixas `[ ]`; no máximo 15 linhas, o resto vai ao anexo.
- Papel do adulto dito uma vez quando é igual em todas as etapas; tarefas iguais da criança descritas uma
  vez com a lista de etapas.
- "Como cortar": passos "Corte 1…N" gerados dos cortes guilhotinados do plano, com retalho, posição,
  medida a partir da borda e comprimento do corte. `guide_offset_mm` (afastamento lâmina–borda da sapata,
  medido pelo usuário) calcula a posição da régua-guia; sem ele, o caderno explica como medir.
- "Folhas de traçagem": bruto de cada peça, contorno por pontos (quando não é retângulo), recortes e furos
  cotados a partir da borda esquerda e da base; peças com topo entre dois painéis recebem a instrução de
  cortar depois de montar a caixa, medindo o vão.
- "Cortes inclinados" e pasta `gabaritos/`: um PDF A4 1:1 por ângulo não ortogonal do projeto
  (`gabarito-angulo-25_0.pdf`), com barra de conferência de 100 mm.
- Cotas de oficina arredondadas a 0,5 mm com vírgula decimal (`fmt_mm`) no caderno, no manual (bruto) e nas
  tabelas de materiais e de plano de corte. CSV e JSON mantêm a precisão completa.

### Manual por etapas
- O esquema genérico de junta em L só aparece quando todos os contatos daquele método são face–topo
  ortogonais; nos demais (seção, inclinado, topo com topo) o manual diz que o esquema foi omitido.
- Alerta de topo fino vira pendência da etapa ("Topo fino recebendo parafuso, preferir sarrafo").

### Anexo técnico
- Requisitos do brief em português (`plain`), sem sintaxe de dicionário; histórico em uma linha.
- Triagem técnica em tabelas: massa por peça e componentes, forças críticas por sentido, casos de carga
  (força horizontal, margem, situação, escorregamento), caminhos de compressão, flexão, riscos e aberturas
  agrupadas por tamanho, com a faixa de atenção de 89–229 mm. Esquema lateral no sentido mais fraco com
  centro de massa e forças críticas. Bloqueios agrupados por momento. JSON completo só em `99-dados`.

## Fase D — trilha STEAM da criança

- `adapters/steam_trail.py`: `build_trail(project, brief, technical)` e `export_trail_pdf`. Com
  `family=true`, `export_builder_documents` grava `trilha-da-crianca.pdf`; a auditoria confere a presença
  (`checks.trail`).
- Sessões, em ordem sugerida e todas opcionais: o que vamos construir (arte/design); medir e comparar
  (matemática, com a maior abertura real e o envelope); ângulos de verdade (se houver corte inclinado);
  por que as coisas tombam (ciência/engenharia, maquete de papelão em escala 1:4 comparando o sentido mais
  fraco com o oposto, com as forças da triagem); como as peças ficam juntas (cola face × borda em
  retalhos); acabamento e cuidado.
- Cada sessão tem objetivo, pergunta, materiais, atividade, segurança, registro e os dados do projeto
  usados. Proposta livre, sem alinhamento curricular declarado (decisão pendente do autor do plugin).

## Fase E — generalização

Motivo: a revisão do usuário apontou que as fases A–D ficaram presas ao caso da casa de boneca. O plugin
deve acompanhar qualquer ideia (marcenaria, circuitos, casa, oficina, artesanato) até a execução, com
documentação no estilo das comunidades maker (Instructables, Manual Maker).

### Geometria e corte (`builder_layout.py`)
- `curve_edges` / `curved_parts`: sequências de ≥ 4 arestas menores que 30 mm são curva. Não geram
  gabarito de ângulo; a peça entra nos moldes 1:1 e a folha de traçagem manda traçar pelo molde.
- `cut_method(saws, cut_by, tools)`: tico-tico, circular, bancada, serrote, serra genérica ou `supplier`
  (lista para a madeireira). Os passos de corte nomeiam o material (chapa, tábua, sarrafo).

### Brief (`project_brief.py`)
- `stock`: lista de `{kind: sheet|board|stick|other, material, size_mm, thickness_mm, thickness_status,
  source, cut_by: self|supplier|mixed}`. Classes B/C exigem `stock` ou o antigo `sheet`.
  `normalize_tools` devolve também o tipo de serra.

### Estabilidade (`structural_checks.py`)
- `force_points=[{label, height_mm, basis}]` (até 6): forças críticas por ponto e sentido;
  `weakest_point`. Apoio em linha ou ponto (roda poligonal, perna inclinada) aceito e registrado em
  `line_contact_supports`. Rodas = componentes `wheel` + peças redondas apoiadas; `rolling_axes` e
  `rolls_before_tipping` por linha; o sentido mais fraco considera só os sentidos em que o objeto não rola.
- Limitação: rampa, freio e torque de partida não são calculados.

### Trilha STEAM (`steam_trail.py`)
- Sessões escolhidas pelas características do projeto: envelope, maior peça, abertura, ângulos reais,
  círculos (voltas por metro quando há rodas), movimento, tombamento, uniões, acabamento. Sem vocabulário
  de um objeto específico.

### Guia passo a passo (`step_guide.py`)
- `validate_guide` / `export_step_guide` (também pelo `workflow.py`): introdução, materiais por tipo,
  segurança, esquema (obrigatório como aviso em circuitos), passos curtos com imagem, conferência e
  tarefa da criança, encerramento e fontes. Gera `guia.pdf`, `guia.md`, `guia.json` e `imagens/`.
- Princípios em `plugin/references/documentacao-passo-a-passo.md`.

### Testes
`adapters/test_094_generic.py`: carrinho com rodas (tábuas, rodas de 48 segmentos, puxador), caixa de
tábuas cortada pela madeireira (caderno completo) e lanterna de LED em papelão (guia sem CAD).
O caderno do carrinho foi gerado e as páginas de corte, anexo e trilha inspecionadas. Correções que vieram
dessa inspeção: rodas não definem "vão a medir" entre peças; cenários de uso e campos do material
traduzidos no anexo; pendências "Definir a união" agrupadas; pergunta da trilha quando os dois sentidos
dão quase a mesma força.

## Fora desta rodada
- Geração automática de sarrafos para contatos de topo fino e predefinição de uniões que leve a M3.
- Alinhamento da trilha à BNCC, faixas etárias e formato por sessão.
- Teste em iPad real e avaliação humana do caderno por um iniciante.
