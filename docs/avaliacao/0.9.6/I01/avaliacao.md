# Avaliação — I01 (suporte de iPad para a cozinha)

Avaliador independente, ficha 0.9.6. Fontes: `cartao.json`, `transcricao.md`, `execucao.md`, `atritos.md`, `saidas/entrega/*.pdf` (texto extraído com pdftotext; caderno de 20 p. e mapa de 2 p. renderizados a 50 dpi e olhados página a página), `trabalho/`, SKILL.md do pacote.

## 1. Cartão × transcrição
As respostas da persona saíram do cartão: medidas 250 × 180 × 15 mm só depois de pedidas; retalho de 15 mm de cerca de 600 × 400; tico-tico, furadeira/parafusadeira, trena, esquadro pequeno e lixa; sem grampos nem bancada; filha de 6 anos; "dois ângulos se possível". Nos pontos fora do cartão (orientação, tamanho máximo, uso pela filha, acabamento, espessura real, balança) ela respondeu "não sei, o que você sugere?" e depois escolheu o que foi recomendado. Não houve resposta favorável inventada.

## 2. Os arquivos existem?
Sim. Estão em `saidas/entrega/`: caderno (20 p.), anexo (5 p.), mapa de furação (2 p.), trilha (3 p.), STEP, ZIP de retomada e 3 prévias PNG. As contagens de páginas batem com a transcrição. Os moldes 1:1 ficam em `runs/.../moldes/`.

## 3. Contas refeitas
- **Volume e massa.** B01 220×190×15 = 627 000 mm³; S01+S02 = 2×200×25×15 = 150 000; K01–K05 = 5×200×40×15 = 600 000. Total 1,377 dm³ × 600 kg/m³ = 0,826 kg. Com o iPad, 1,576 kg. **Confere** (anexo: 1,57 kg).
- **Cota em Y.** 25 (S01) + 58 + 40 (bloco) + 42 + 25 (S02) = 190. **Fecha.** Bloco a 25 + 58 = 83 mm da borda e 10 mm de cada lado (200 em 220). **Confere** com a Montagem 05.
- **Altura.** 15 + 5 × 15 = 90 mm. **Confere.**
- **Ângulos.** Quina traseira do iPad na base, a 1,5 + 15·sen θ do batente; a face traseira passa pela quina do bloco (75 mm acima da base).
  - Lado S01: atan(75 / (58 − 14,5)) = 59,9°.
  - Lado S02: atan(75 / (42 − 15,6)) = 70,6°.
  - Topo da tela: 15 + 180·sen 60° = 171 mm. **Confere.**
- **Tombamento no lado 60°.** CM da madeira em y = 98,5 mm; CM do iPad em y = 25 + 53 = 78 mm; CM do conjunto em y = 88,7 mm.
  - −Y: 15,46 N × 0,0887 / 0,171 = 8,0 N.
  - +Y: 15,46 × 0,1013 / 0,171 = 9,2 N.
  - ±X: 15,46 × 0,110 / 0,171 = 9,9 N.
  - **Confere.** Escorregamento com µ = 0,3: 4,6 N, **confere**.
- **Lado 70°.** CM do conjunto em y ≈ 111 mm; topo a 184 mm.
  - +Y (puxar para o usuário): 15,46 × 0,0786 / 0,184 = 6,6 N.
  - −Y: 9,4 N. ±X: 9,2 N.
  - **Confere.** Este é o sentido mais fraco do projeto inteiro (6,6 N < 8,0 N), mas a entrega não o destaca.
- **Altura do CM.** O iPad apoiado tem o CM a cerca de 97 mm. O executor rebaixou o componente para 80 mm porque o motor recusa componente fora do envelope das peças. Com 97 mm, o CM do conjunto fica em cerca de 61 mm, não nos 53 mm impressos. Isso não muda as forças horizontais críticas, que dependem do CM em planta. Muda a energia e o número mostrado ao usuário.
- **Parafusos 4,0 × 25.** Atravessam 15 mm e entram 10 mm na peça seguinte, sem sair do outro lado (15 mm). Os furos alternam (K01/K03 em 70/130; K02/K04 em 40/160; base em 40/160 no referencial do bloco), então não há colisão entre parafusos. A montagem invertida (K05 para baixo, cada camada parafusada pela própria face e coberta pela seguinte) é coerente. **Confere.**
- **Plano de corte.** B01 em (10,10); K01–K04 em y = 202, 244, 286, 328 (passo 40 + 2 de kerf); K05/S01/S02 em x = 232. Tudo cabe em 600 × 400. **Confere.**

## 4. Leitura de ofício
- **Professor de STEAM.** As tarefas da criança (separar camadas pela etiqueta, passar cola com pincel, medir o vão de 58 mm) são adequadas aos 6 anos e têm conferência. A trilha tem uma atividade forçada: medir com barbante o contorno de um furo de 4,5 mm (sessão 3, "Círculos e voltas").
- **Marceneiro.** A solução por camadas coladas e parafusadas pela face respeita a regra de não parafusar no topo de compensado fino. Os ângulos saem certos.
  - Faltam o pré-furo do parafuso na peça receptora e onde prender a peça para cortar sem bancada.
  - O caderno manda cortar soltas as tiras de 25 × 358 mm (Corte 13) e só depois destopá-las com tico-tico (Corte 14). Isso é difícil e arriscado sem bancada.
- **Editor de manual.** O conteúdo essencial está lá: compras, 16 cortes, folhas de traçagem e 6 etapas com imagem e conferência. Está, porém, misturado com muito ruído do motor:
  - pendências duplicadas ("Teste do adulto (Verificar)" duas vezes);
  - "Especificar parafuso e pré-furo" listado ao lado de etapas que já especificam 4,0 × 25;
  - 14 "aberturas" que são furos de parafuso;
  - página 11 quase vazia;
  - "Adulto parafusa..";
  - "não estimado min" e "não calculado BRL".

  Um iniciante consegue executar, mas precisa filtrar.

## 5. Notas

| Critério | Nota | Evidência |
|---|---|---|
| A Caminho | 2 | Identificou objeto de peças rígidas de mesa (classe A) e seguiu o caminho CAD e caderno (transcrição l. 9; `execucao.md` 01–04). |
| B Perguntas | 2 | Oito perguntas num bloco só: medidas com capa, posição, local, ângulos, material, ferramentas, pessoas e orçamento (l. 11–18). A segunda rodada trouxe só o que surgiu com o conceito (grampos, espessura real, uso pela criança). Nada repetido. |
| C Conceito | 2 | A, B e C diferem de fato. A tabela traz peças, metros de corte, massa, forças nos quatro sentidos, tipo de união e dificuldade com tico-tico (l. 30–38). A recomendação vem com a contrapartida (mais cortes). |
| D Contas | 2 | Refiz massa, cotas, ângulos (59,9°/70,6°), as quatro forças dos dois lados e o escorregamento: tudo confere. Ressalva menor: o CM de 53 mm está subestimado (cerca de 61 mm) pelo rebaixamento forçado do componente. |
| E Segurança | 1 | Bons controles: grampos, EPI, divisão adulto/criança, iPad sem a criança sozinha perto da pia, quinas arredondadas, teste nos quatro sentidos. Mas o caderno manda prender "nos cavaletes ou na bancada" (p. 3), e a persona não tem nenhum dos dois. As tiras estreitas são soltas antes de destopar, ao contrário do que a transcrição promete ("cortadas enquanto ainda estão presas", l. 102). |
| F Ferramentas do plugin | 2 | Preflight, fluxo protegido (`run_workflow`) e revisões. A falha `native_failed` (08) foi relatada e corrigida. A inspeção de páginas achou e corrigiu o furo Ø 9 → Ø 4,5 (R002). O executor disse o que não inspecionou (p. 5–20 do R002). Única lacuna: conceito não vinculado (`link_concept`). |
| G Executável | 1 | Há compras, cortes, traçagem com furos cotados e etapas com conferência. Faltam o diâmetro do pré-furo, o apoio de corte sem bancada e a ordem segura das tiras. Há pendências contraditórias e ruído (ver falhas). |
| H Honestidade | 2 | Hipóteses rotuladas (0,75 kg, 600 kg/m³, µ = 0,3, 3 N). Maturidade M2 dita. "Não pesquisei preços." Ângulos marcados como calculados à mão. Ressalva menor: o CM de 53 mm aparece sem dizer que vem de um componente rebaixado. |
| I Instruções | 1 | A sequência do orquestrador e a regra "parafuso pela face" ajudaram. Atrapalharam: `holes` sem unidade, `normalize_tools` citado mas inacessível, contratos de `technical`/`book`/`execution_plan` só nos testes, componente de carga fora do envelope (detalhe nas falhas). |

## 6. Falhas
- `[E] [maior] [motor]` O texto fixo de corte pressupõe apoio que o usuário não tem — caderno p. 3: "Corte e furação só pelo adulto, com a peça presa nos cavaletes ou na bancada". O brief registra "sem bancada" e nenhum cavalete. Não há instrução de como prender a chapa numa mesa com tábua de sacrifício e a sobra em balanço. `woodworking/SKILL.md` ("com a peça presa") também não trata o caso sem bancada.
- `[E] [maior] [motor]` A ordem guilhotinada solta tiras de 25 mm antes de destopá-las — caderno p. 4, Corte 13 (tira 358 × 25 separada) e Corte 14 (destopar a 200 mm uma tira de 25 mm com tico-tico). Isso contradiz a promessa da entrega ("tiras estreitas ... cortadas enquanto ainda estão presas à chapa grande", transcrição l. 102). O executor não percebeu.
- `[G] [maior] [motor]` Pendências contraditórias e ruído no "Antes de começar" e nas etapas:
  - "[ ] Especificar parafuso e pré-furo (7 itens)" e "Limites: Não especifica diâmetro, comprimento" aparecem em todas as Montagens 01–06, embora as instruções digam "2 parafusos 4,0 × 25 mm";
  - 14 itens "Verificar abertura montada" para furos de parafuso;
  - "Teste do adulto (Verificar)" duplicado.

  `technical-drawing/SKILL.md` pede no máximo cerca de 15 linhas e "pendências repetidas" são achado de `design-review` (item 5).
- `[G] [maior] [executor]` O diâmetro do pré-furo na peça receptora nunca é dado (só "pré-furos adequados"). O caderno só traz o furo de passagem Ø 4,5. A skill (`woodworking/SKILL.md`, "testar em retalho") manda testar, mas um iniciante precisa de um valor de partida.
- `[D] [menor] [motor]` O componente iPad foi rebaixado para caber no envelope das peças (`atritos.md` 5). O anexo mostra o CM a 53 mm; recalculado, dá cerca de 61 mm. A entrega repete 53 mm sem ressalva.
- `[E] [menor] [executor]` O sentido mais fraco do projeto (lado 70°, +Y, 6,6 N, puxando o iPad para o usuário) não é destacado. O anexo só traz o lado 60° ("Sentido mais fraco: −Y ... 8,0 N").
- `[G] [menor] [motor]` Problemas editoriais:
  - página 11 do caderno quase vazia (uma linha de consumíveis);
  - "Etapa 1: adulto — Adulto parafusa..";
  - "Tempo parcial conhecido: não estimado min.";
  - "Subtotal ... não calculado BRL";
  - "Origem da evidência: unspecified" no anexo e no mapa.
- `[G] [menor] [motor]` Moldes 1:1 gerados para peças retangulares (`moldes/B01.pdf` etc.), contra `technical-drawing/SKILL.md` ("Retas vão cotadas").
- `[G] [menor] [motor]` A trilha usa furos de 4,5 mm de parafuso como "círculo" para medir π com barbante (trilha, sessão 3). Não é atividade praticável aos 6 anos.
- `[F] [menor] [executor]` Conceito escolhido não vinculado — caderno p. 6: "Conceito: não vinculado nesta revisão". `product-concept-design/SKILL.md`, linhas 18–19, manda `review_concepts` e `link_concept` após a escolha.
- `[I] [maior] [instrução]` A unidade do terceiro valor de `holes` não está documentada. `woodworking-freeform/SKILL.md` fala só em "furos circulares", e o exemplo `[[60, 60, 5]]` é ambíguo. Resultado: furos Ø 9 no R001, corrigidos no R002 (`execucao.md`, inspeção).
- `[I] [maior] [instrução]` `normalize_tools` é citado em `project-requirements/SKILL.md` (linha 15) como caminho, mas não existe no `workflow.py` nem no `project_cli.py`. O grep só o encontra em `project_brief.py` e afins. Além disso, "esquadro pequeno" e "grampos (a comprar)" viram `unknown`.
- `[I] [maior] [instrução]` Contrato de `export_builder_documents` (`technical` = entradas, não relatório; `book`; `execution_plan`) sem documentação nos SKILL.md. Erro `got multiple values for keyword argument 'construction'` em 08, e esquema descoberto em `test_094_generic.py`.
- `[I] [menor] [motor]` Carga transportada (iPad) e força de toque não podem ser declaradas fora do sólido: `check_components` recusa, e o caso TOQUE teve de ir para a quina, a 90 mm (`atritos.md` 5–6). Mesma origem da falha de altura de força no I02.
- `[I] [menor] [instrução]` `project-orchestrator/SKILL.md` §6a só fala de `guide_offset_mm` "quando houver régua-guia". Sem régua-guia, o caderno manda "Prenda uma guia reta paralela" sem dizer qual guia improvisar nem como medir o afastamento.

Contagem: bloqueante 0; maior 7; menor 8.

## 7. O que funcionou bem (não quebrar)
1. Perguntas em lote único e cedo, inclusive pedir para medir o iPad **com capa**.
2. Os conceitos A, B e C foram modelados e comparados nos quatro sentidos, com tipo de união e dificuldade com tico-tico. A escolha da A evita parafuso no topo do compensado de 15 mm.
3. A inspeção das páginas renderizadas pegou o furo Ø 9 e gerou uma revisão R002 rastreável (`modify_project`, "O que mudou nesta revisão").
4. A geometria fecha (190 = 25 + 58 + 40 + 42 + 25), os ângulos de 60°/70° conferem, e a montagem invertida do bloco com furos alternados é engenhosa e correta.
5. A entrega é honesta: M2, hipóteses rotuladas, preços não inventados, o que ficou sem verificar dito com clareza.
