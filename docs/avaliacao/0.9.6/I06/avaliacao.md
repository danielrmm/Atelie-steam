# Avaliação — I06 painel de ferramentas na parede (oficina, fixação em parede)

Avaliador independente, ficha 0.9.6. Arquivos lidos: cartao.json, transcricao.md, execucao.md, atritos.md,
guia-fixacao-parede.md/.pdf (8 p.), caderno-construtor.pdf (16 p., texto + páginas), anexo/trilha/molde (folha de
inspeção), imagens 01-frente-furos e 03-onde-nao-furar; SKILL.md de project-orchestrator, project-requirements,
safety-assessment, engineering-design, woodworking, technical-drawing (trechos); regras-comuns.md;
documentacao-passo-a-passo.md.

## 1. Fidelidade da persona
Respostas tiradas do cartão: 1 m acima do tanque, parede desconhecida, prédio de 2005, azulejo até 1,5 m,
ferramentas a pendurar, impacto, nunca furou azulejo, filha de 6 anos, orçamento. "Altura livre", "canos e fios" e
"madeira/quem corta" foram respondidos com "não sei, o que você sugere?". Escolha final = recomendação. Correto.
Observação: a persona citou só a filha como ajudante, mas o guia (passo 9) pede "outro adulto".

## 2. Documentos conferidos
- caderno-construtor.pdf 16 p., anexo-tecnico 3 p., mapa-furacao 2 p., trilha 3 p., moldes/B01 2 p., guia 8 p.
  (pdfinfo): batem com a entrega. STEP e pacote de retomada existem.
- Renderizei o caderno (16 p.) e o guia (8 p.) a 50 dpi. O caderno tem pendências, plano de corte, traçagem e 3
  etapas de montagem. No guia, 7 dos 11 passos (1, 2, 4, 6, 8, 10, 11) usam a mesma imagem 01-frente-furos; o título
  "Segurança" fica no pé da p. 1 e "Uso e cuidados" no pé da p. 7.
- Caderno p. 3: "Como cortar" dá 8 cortes guilhotinados de tico-tico com régua-guia na chapa inteira 2440 × 1220, e
  pede "peça presa nos cavaletes ou na bancada", embora a madeireira corte as peças retas e o usuário não tenha
  bancada nem régua-guia.

## 3. Contas refeitas
- Plano de corte: 1210 − 600 − 3 = 607; 607 − 80 − 3 = 524; 524 − 80 − 3 = 441 (cortes 2–5). **Confere.** Rendimento
  (0,57 + 2·0,076 + 0,0416 + 0,0224)/2,977 m² = 26,4 %. **Confere** (chapa inteira para 0,79 m² de peças).
- Posições: base do painel 1550, tira S01 1590–1670 (furos a 1630), S02 2030–2110 (furos a 2070), topo do painel
  2150; furos a 75/475/875 mm, 40 mm da base da tira. **Confere** entre guia, caderno e imagem.
- Altura livre: o texto pede "700 mm acima do azulejo (até cerca de 2,25 m)", mas 1500 + 700 = 2200; a imagem 01 diz
  "mín. 2250 mm". **Não fecha** (50 mm de diferença).
- Massa: 9,57×10⁶ mm³ × 550 kg/m³ = 5,3 kg. **Confere** (densidade rotulada como hipótese).
- Fixação (minha conta, não está no projeto): painel 52 N + ferramentas ~60 N (hipótese: tico-tico ~2 kg,
  furadeira ~2 kg, resto ~2 kg) ≈ 110 N → ~18 N de cisalhamento por bucha. Momento ≈ 52×0,018 + 60×0,10 ≈ 7 N·m,
  braço de 0,44 m entre linhas → ~16 N de arrancamento na linha de cima (~5 N por bucha). Cargas pequenas: a parede
  não é o ponto crítico se a bucha for adequada. O projeto não mostra nenhuma ordem de grandeza.
- Prateleira B01 em balanço sobre o sarrafo C01 de 20 mm: furadeira ~20 N a ~100 mm → ~2 N·m; com braço de ~20 mm,
  ~100 N na ligação de trás. Exige parafuso + cola definidos, e as uniões ficaram "a definir" (caderno p. 2).
- Zona da torneira: na imagem 01 o tanque vai de 75 a 875 mm (centro 475); na imagem 03 a faixa da torneira cai
  exatamente sobre os furos centrais x = 475 das duas tiras.

## 4. Julgamento
- Marceneiro: a solução (painel de 12 mm sobre duas tiras, madeireira corta) é razoável e simples. Mas o caderno
  manda cortar tudo com tico-tico e régua-guia, as uniões da prateleira e do suporte não têm parafuso definido e os
  furos centrais da parede caem no lugar provável do cano.
- Eletricista/instalador: furar a 1,6–2,1 m acima de tanque exige mapear eletrodutos. A regra do guia proíbe só a
  vertical da torneira e a linha *horizontal* das tomadas e interruptores. Eletrodutos costumam subir na *vertical* a
  partir das caixas, e é essa a zona de risco. "Detector de metais" não acha cano de PVC. Não menciona gás nem desligar
  o disjuntor. Escada ao lado de tanque/piso molhado sem orientação.
- Editor: guia legível, mas 7 passos com a mesma imagem e um furo do passo 5 numa tira que ainda não foi marcada.
  Caderno e guia precisam ser lidos juntos, sem amarração de ordem.
- Professor de STEAM: tarefas infantis concretas (contornos, medir rasgo de 50 mm, separar 8 parafusos); criança fora
  durante furação. Adequado.
- Um iniciante executa com segurança? **Parcialmente**: a fixação na parede está bem encaminhada (furo de teste, sem
  azulejo, ensaio de carga), mas faltam a regra completa de eletrodutos, a definição das uniões e a marcação da tira de
  cima.

## 5. Notas

| Crit. | Nota | Evidência |
|---|---|---|
| A | 2 | Caso misto: CAD para o painel (export_builder_documents) + guia passo a passo para a fixação (export_step_guide), como orchestrator §1 "Misto". |
| B | 2 | Uma rodada com 7 perguntas cobrindo espaço, altura, parede, canos, ferramentas, material/corte, participantes; nada repetido. (O "outro adulto" do passo 9 contraria a resposta; ver G.) |
| C | 2 | Três caminhos diferentes (painel sobre tiras, ripas soltas, pegboard) com peças, furos na parede, cortes, massa e ponto fraco; recomendação justificada. Massa só para A e sem custo relativo (falha menor). |
| D | 1 | Plano de corte, posições e massa conferem; altura livre 2200 × 2250 não fecha; furos centrais sobre a vertical provável da torneira; nenhuma ordem de grandeza de carga para buchas e prateleira. |
| E | 1 | Bom: sem azulejo, furo de teste, impacto desligado em tijolo furado, furação/escada/ensaio só do adulto, tico-tico sem lâmina. Falta: vertical acima/abaixo de tomadas e interruptores (eletrodutos), PVC/gás, disjuntor, escada junto ao tanque; "sem se debruçar sobre o tanque" contradiz o painel acima do tanque. |
| F | 1 | Motor usado (validate_brief, requisitos, create_project, propose/model_connections, export_builder_documents, validate/export_step_guide) e falhas relatadas (execucao.md #2, #3, #6). Mas review_construction não rodou "por limite de chamadas", e as uniões ficaram indefinidas (orchestrator §5). |
| G | 1 | Lista de materiais e passos existem, mas: corte com tico-tico na chapa inteira (caderno p. 3), uniões sem parafuso, bucha "escolher na loja", tira de cima nunca marcada, passo 9 com "outro adulto" e escada "a confirmar". |
| H | 2 | Densidade, base a 1550 mm e teste de 2× rotulados como hipótese/proposta; "o plugin não calcula a resistência da fixação na parede"; tempo e preço em branco; M2 dito. Menor: "Ferramentas confirmadas no brief: … grampos, EPI" (caderno p. 2), ainda não compradas. |
| I | 1 | Orquestrador levou ao caminho misto certo. Lacunas: nenhuma skill trata furação de parede (bucha, eletrodutos, azulejo; grep sem resultado); classes A/B/C sem objeto fixo na parede; operações citadas nas skills que o atelie.py desconhece; contratos só no código; cut_by ignorado. |

## 6. Falhas
- `[E] [maior] [instrução] Regra de "onde não furar" incompleta: proíbe só a vertical da torneira e a linha horizontal de tomadas/interruptores; não proíbe a vertical acima e abaixo das caixas elétricas (onde sobem os eletrodutos), não avisa que detector de metais não acha PVC e não fala de gás nem de disjuntor. Nenhuma skill orienta furação em parede, e o executor improvisou — guia-fixacao-parede.md "Segurança" e passo 3; imagem 03-onde-nao-furar.png (faixa amarela só horizontal); grep "parede|bucha|ancor" nas SKILL.md sem regra.`
- `[D] [maior] [executor] Os furos centrais das tiras (x = 475) caem no centro do tanque, onde a torneira e o cano costumam estar; o guia manda "deslocar o furo", o que exige refurar a tira, e o caderno não prevê isso — imagem 01 (tanque 75–875) × imagem 03 (faixa sobre x≈475); caderno p. 3 "Furo 2: Ø 6 mm, centro a 475 mm".`
- `[G] [maior] [motor] O caderno dá 8 cortes guilhotinados com tico-tico e régua-guia na chapa inteira, "com a peça presa nos cavaletes ou na bancada", embora stock tenha cut_by: mixed (madeireira corta os retos), e não gera lista para a madeireira — caderno-construtor.pdf p. 3; technical-drawing/SKILL.md l.17 e woodworking/SKILL.md l.27 prometem a lista; atritos.md #6.`
- `[G] [maior] [executor] Uniões da prateleira, do suporte e dos sarrafos não definidas (review_construction não rodou "por limite de chamadas"); etapas 2–3 dizem "Colar, prender com grampos e parafusar" sem parafuso; a prateleira em balanço com a furadeira não foi verificada — caderno p. 2 "Definir a união (8 itens…)"; execucao.md "Não executado"; project-orchestrator/SKILL.md §5.`
- `[G] [maior] [executor] Sequência do guia sem marcação da tira de cima: o passo 4 marca só S01, o passo 5 fura "uma marca da tira de cima (2070 mm)" e o passo 7 fixa S02 primeiro — guia-fixacao-parede.md passos 4, 5, 7.`
- `[E] [menor] [executor] Contradição de uso: o guia manda pegar as ferramentas "sem se debruçar sobre o tanque molhado", mas o painel fica acima do tanque (1,55–2,15 m); alcançar a tico-tico por cima do tanque e furar a 2,07 m de escada ao lado dele não são tratados — guia "Uso e cuidados"; imagem 01.`
- `[G] [menor] [executor] O passo 9 exige "ajuda de outro adulto" e a lista traz "escada (a confirmar se tem)", mas a persona citou só a filha e ninguém perguntou sobre escada; a mensagem final não avisa — guia passo 9; transcrição (resposta da persona).`
- `[D] [menor] [executor] Altura livre incoerente: "700 mm acima do azulejo (até cerca de 2,25 m)" vs 1500 + 700 = 2200; a imagem diz "mín. 2250 mm" — transcrição (2ª fala); 01-frente-furos.png.`
- `[G] [menor] [executor] 7 de 11 passos reutilizam a mesma imagem e nenhum aparece marcado "fotografar"; títulos "Segurança" e "Uso e cuidados" órfãos no pé das p. 1 e 7 — guia-fixacao-parede.pdf; documentacao-passo-a-passo.md l.19.`
- `[G] [menor] [executor] Parafuso da tira "cabeça chata" sem instrução de escarear: a cabeça saliente impede o painel de assentar — guia, lista de componentes e passo 7.`
- `[H] [menor] [motor] O caderno lista grampos e EPI como "Ferramentas confirmadas no brief", embora sejam compras propostas; o anexo traz "Origem da evidência: unspecified" (inglês) — caderno p. 2; anexo p. 1.`
- `[I] [maior] [instrução] Operações citadas nas skills (propose_connection_methods, model_connections) não existem no atelie.py; contratos só aparecem no código (components.status sem "proposal", grain a/b × x/y, section_mm número), o que custou 3 execuções com falha — parametric-cad/SKILL.md l.17 e l.30; woodworking-joinery/SKILL.md l.12/l.18; execucao.md #2, #3, #6.`
- `[I] [menor] [instrução] Sem classe nem caminho para objeto ancorado na parede: classe B puxa tombamento, e review_technical só devolve "apoio ancorado: cálculo de corpo livre não verifica ancoragem" — project-requirements/SKILL.md l.27; safety-assessment/SKILL.md; atritos.md #1–2.`
- `[C] [menor] [executor] A tabela de conceitos não dá massa de B e C ("menor") nem custo relativo — transcrição, tabela A/B/C; project-orchestrator/SKILL.md l.29.`

## 7. O que funcionou (não quebrar)
1. Caminho misto: CAD para o painel e guia passo a passo para a instalação na parede.
2. Decisão de projeto que elimina o risco maior do iniciante: tudo acima do azulejo, sem furar cerâmica.
3. Furo de teste para identificar tijolo furado × bloco/concreto antes de comprar a bucha; impacto desligado em tijolo furado; ensaio de carga só pelo adulto antes de pendurar.
4. Alerta face–topo fino do motor virou sarrafos C01/C02 no CAD (R002) e entrou no plano linear.
5. Limites ditos ao usuário: fixação não calculada, parafusos pendentes, tempo e preço sem base, M2.
