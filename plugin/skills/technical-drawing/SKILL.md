---
name: technical-drawing
description: "Gere desenhos técnicos, vistas ortogonais, cotas, detalhes construtivos, explodidos e manuais de montagem coerentes com a geometria."
---

# Desenho técnico e montagem
- Derive planta, frente, lateral, cortes e perspectiva da geometria paramétrica, escolhendo projeção explicitamente. Especifique unidades, revisão, identificação, escala nominal ou sem escala, material e tolerâncias. Não medir pela imagem se não estiver em escala. Use cotas com linhas auxiliares, setas e números legíveis; não omitir dimensões críticas.
- Identifique peças por IDs iguais aos da lista de materiais e do CAD. Mostre espessuras, interfaces, furos, orientação, abertura e fixações; distinguir arestas ocultas e detalhes. Não duplicar cotas contraditórias.
- Faça desenho vetorial SVG/DXF gerado matematicamente quando possível; renderize para inspeção. Não chamar um SVG de DXF; não afirmar conformidade normativa sem verificar norma vigente e escopo.
- Manual: ferramentas, preparação, sequência de montagem, referências às peças, checagens intermediárias, tarefas do adulto e tarefas seguras da criança, inspeção final e manutenção. Perspectiva explodida ajuda a compreensão, mas não substitui vistas cotadas.
- Entregar arquivos editáveis e visualização quando possível; incluir legenda de hipóteses e versão. Use `../../references/ficha-projeto.md` como índice e `../parametric-cad/scripts/painel_box.py` para exemplo específico de vistas.

## Padrão gráfico 0.2 — obrigatório para entregáveis de fabricação
- Separar uma prancha de conjunto com perspectiva montada e explodida, vistas gerais cotadas, fichas de cada peça, plano de corte e sequência de montagem quando pertinente. Para projetos reais, especificar interfaces, furos, fixadores, tolerâncias, detalhes e seções que esclareçam juntas; não inventar parâmetros ausentes.
- Preferir vetores técnicos de um modelo CAD, com projeção ortográfica, linha de contorno mais forte, linhas auxiliares e cotas finas, linhas ocultas tracejadas quando necessárias; hierarquia de texto, contraste, espaços em branco, escala declarada, unidades, legenda e carimbo com revisão e status. Não usar imagem sintética generativa como desenho de fabricação.
- Utilizar PDF A3/A4 em escala de impressão declarada quando possível. Cotas legíveis e associadas aos pontos geométricos reais; comparar dimensões com BOM; impedir cortes/arestas ou textos fora da página. Evitar cotas atravessando detalhes, etiquetas ocultas e perspectivas ambíguas. Revisar renderização de todas as páginas, inclusive zoom para cotas. Corrigir e renderizar novamente. Distinguir perspectiva ilustrativa de projeção CAD, não alegar conformidade formal com ABNT/ISO sem validação.
- Preferir DXF com entidades DIMENSION reais e contornos fechados em milímetros; exportar contornos de corte separados de anotações quando destinados a CNC, verificar unidade e importar novamente. Um DXF de peças cotadas não é um programa de usinagem.
- Exemplo novo: `../parametric-cad/scripts/pranchas_box.py` gera pranchas A3 vetoriais, STEP, DXF e CSV de uma caixa de oito painéis com abertura retangular. Leia `../parametric-cad/scripts/README-0.2.md`; não use a geometria restrita como gerador universal. Sem motor disponível, indicar claramente a limitação e não produzir um desenho fictício.

## Montagem 0.3
Quando houver conjunto, derive sequência gráfica da geometria; uma etapa por quadro, destaque peças novas, mantenha IDs e orientação, declare escala ou ausência dela, explicite contato e fixação. Incluir vistas de juntas com referência às peças, mas não inventar ferragens. Verificar explodida sem etiquetas sobrepostas; reavaliar oclusão e contraste. Para projeto de painéis, usar oficina.html como protótipo de vistas interativas, com revisão visual antes da entrega.

## Visualização acessível 0.4
Entregar uma representação estática de cada modelo em PNG, além de SVG/STEP quando úteis. O HTML deve incorporar a primeira imagem raster e a BOM nominal antes da execução de scripts; controles só aparecem quando a inicialização termina. Oferecer links separados para vista montada, explodida e corte. Evitar divergência entre modelo impresso e BOM modificada. Projeções de caixas não substituem pranchas cotadas nem HLR de CAD; manter requisitos 0.2/0.3 para documentação de fabricação.

## Evolução 0.5
Fornecer cortes dimensionados e detalhes ampliados mostrando profundidade e largura de usinagem, espessura residual, referências de centros e diâmetros de furos. Entregar PNG/SVG e STEP, DXF de contorno quando aplicável. Para engrenagem indicar módulo, dentes, círculo primitivo, distância entre centros, espessura, furo e limites do perfil. Manter interface na conversa com desenho matemático e fallback estático.

## Detalhamento 0.6
Fornecer perfis complementares com IDs, passo, profundidade, folga, unidades e escala; separar contorno fechado DXF sem anotações e desenho cotado. Verificar a geometria contra BREP, revisar imagens e distinguir perspectiva de desenho executivo.


## Evolução 0.7 — painéis livres
Para perfis inclinados, mostrar seção transversal e ângulo relativo à horizontal, espessura normal e cotas do bruto; distinguir seção de desenho de fabricação. Usar scripts/desenhos_livres.py dentro da skill parametric-cad para exemplo de projeção OCP, conferir orientação, legibilidade e escala declarada.

## Referências externas — 0.8.2c
Documentos devem atribuir fontes e explicar decisões de adaptação. Preferir desenhos próprios derivados do CAD; imagens externas somente se pertinentes e direitos permitirem. Não confundir imagem de referência com modelo verificado.

## Design e visualização 0.8.2de
Entregue perspectiva preenchida legível e vistas de interior quando úteis; reserve HLR para desenho técnico. Explodido com deslocamentos explícitos e folha de peças, IDs e legenda; cores não são acabamento. Não usar imagens de outra geometria. Renderizar e revisar; indicar se ferragens omitidas.

## Consolidação visual 0.8.2f
Gerar `export_visual_guide` com cores/acabamentos explícitos por peça e textura indicativa, IDs ancorados em pixels visíveis, deslocamentos fornecidos, seções reais e recortes 3D de uniões quando pertinentes. Revisar todas as PNG, indicar oclusões, usar chamadas legíveis; setas são deslocamentos ilustrativos, não trajetórias comprovadas. Para fichas, usar perfil local e tabelas de vértices, recortes, furos e bores espaciais; verificar bruto e distinção entre extrusão longitudinal e espessura. Não inferir áreas de colagem: indicar interfaces selecionadas e verificadas na seção. Explicar a técnica para iniciante, identificar ferramentas/grampos ausentes, sem liberar fabricação. Complementar cotas e sequência com documentação específica quando necessário.

## Manual construtivo 0.8.3
Use export_assembly_manual com etapas explícitas, registros de conexão e ferragens validados e detalhes de seção quando pertinentes. Cada etapa mostra peças novas em verde, duas vistas CAD e IDs; conferir oclusão e legibilidade. Incorporar esquemas de técnica e seção nominal de fixadores, explicar preparação e conferência. Fichas completas em PNG separados; o manual não inclui o plano de corte.

## Caderno integrado 0.9
O caderno 0.9 reúne vistas CAD, planos de corte identificados, medidas em tabelas, manual e fichas em paisagem; use `export_fabrication_book`. Revise o PDF renderizado, cotas e legibilidade. Não tratar desenhos nominais como moldes em escala real.

## 0.9.1a — procedência da entrega
Para caderno normal usar `run_workflow` com `export_fabrication_book`; conferir resultado real e relatório. Se o caminho nativo falhar e for produzido apenas um material alternativo, marcar MODO DEGRADADO na capa e resposta, informar exatamente verificações não executadas. Não entregar desenho inventado. Manter brief/histórico/relatório separados até integração editorial 0.9.1d.

## Ciclo corretivo 0.9.1b
Caderno com especificações deve usar gate require_construction, estoque medido/cotado e registros coerentes; as especificações ainda ficam em sidecar. Não omitir reservas de ajuste ou indicar corte final quando dependente de medição. Mapas de furação, moldes e integração editorial são 0.9.1d.


## 0.9.1c — Estrutura e segurança
Antes de finalizar fabricação, execute `review_technical` via `workflow.py` na revisão CAD e brief confirmados. Verifique densidades e fontes, apoios, cargas de uso e mau uso, caminhos de compressão e flexão quando o modelo analítico couber. Revalide especificações construtivas com as entradas da 0.9.1b. Consulte `skills/parametric-cad/engine/docs/estrutura-0.9.1c.md` no pacote. Se houver bloqueios, proponha correções concretas e recalcule. `require_technical_screen=true` no fluxo de exportação implica também revisão construtiva; não equivale a liberação. Não use limiares universais de segurança; CPSC playground é benchmark opcional, nunca aprovação de brinquedos. Mantenha M2/M3; não atribua M4–M6 com esta triagem. Não ensaie carga com criança; considerar profissional quando houver carga humana/ocupação. Entregue o relatório de hipóteses, cálculos e bloqueios separado do caderno até 0.9.1d.

## Prioridade 0.9.1d — documentação de construção em duas camadas
Para projeto detalhado use `workflow.py` com `export_builder_documents`, conforme `docs/documentacao-0.9.1d.md`. Reutilize o caderno integrado e gere caderno do construtor, anexo técnico, mapa de furação e moldes A4 selecionados. Não invente dimensões, confirmação, preços, tempo, ferramentas, inspeções ou fixações. Revalide entradas de construção e triagem, mostre bloqueios e ações específicas; M2/M3 não liberam fabricação. Imprimir moldes a 100%, verificar 100 mm horizontal e 50 mm vertical fisicamente; distinguir perfil de seção de bruto, face A espelhada, furação lateral em XYZ. Participação infantil condicionada à avaliação por tarefa, material e supervisão; aplicar a prioridade 0.9.2, sem tarefas obrigatórias. Custos/tempos parciais com base declarada. Preservar histórico e dados privados no Drive; no GitHub apenas código e testes.


## Validação 0.9.1e
Usar os critérios de `parametric-cad/engine/docs/validacao-0.9.1e.md` (relativos à raiz skills). Os testes sintéticos não comprovam projeto construível. Distinguir detecção, resolução e verificação; solicitar dados críticos específicos, propor alternativa e repetir o cálculo, sem transformar a lista de bloqueios em projeto final. Conferir seleção de moldes, contagem dos PDFs e etapas práticas ausentes. Nunca atribuir confirmação real, estoque medido ou ensaio a um cenário simulado.


## Prioridade 0.9.2 — finalidade, moldes e retomada
Consultar `../parametric-cad/engine/docs/atualizacao-0.9.2.md`. Exportar documentos com requirements para que finalidade e requisitos ativos acompanhem CAD, caderno e pacote de retomada. Conferir consistência das instruções com o uso, não apenas IDs e hashes.
Selecionar template_ids e template_regions por curva/detalhe, com retas cotadas. Região é [umin,vmin,umax,vmax], recorte nominal, não molde completo; conferir se todos os detalhes necessários continuam cobertos. Validar calibração física separadamente. Mostrar instrução de medir/cortar na montagem, histórico e furações modeladas; não inventar furo para preencher o mapa.
Oferecer PNG independente e HTML com prévia embutida sem JS e importação manual de STEP no WebCAD. Não apresentar link ao site como projeto já carregado ou permanente. Conceitos artísticos divergentes devem ser identificados; desenhos técnicos derivam da revisão CAD.


## Prioridade 0.9.3 — entrega direta no iPad
Leia `../../references/entrega-ipad.md`. Apresente primeiro prévias PNG diretamente na conversa, PDFs individuais e STEP original em link separado. ZIP é complemento para arquivamento e compartilhamento; nunca pré-requisito para consultar, revisar ou acessar o STEP. Se só houver ZIP, extraia os produtos relevantes e entregue-os individualmente. Não pedir ao usuário do iPad para descompactar quando o agente pode disponibilizar os arquivos. HTML com dependências ou links relativos não substitui essa entrega direta. Não prometer STEP interativo na conversa ou modelo já carregado no site sem teste específico.

## Manual ilustrado 0.9.4
Para montagem por iniciante prefira o padrão de `../illustrated-manual/SKILL.md`: vistas encaixar (peça afastada, seta, cola em amarelo) e fixar (parafusos em vermelho), etiquetas código·medida e cotas cinza discretas só do que se mede no passo. Resolva colisão de etiquetas com deslocamento e linha de chamada; números ancorados na geometria, nunca soltos.
