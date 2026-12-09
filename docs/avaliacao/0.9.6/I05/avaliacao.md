# Avaliação — I05 (reparo: porta de armário aéreo raspando)

Avaliador independente · ficha 0.9.6 · material lido: cartão, transcrição completa, `execucao.md`, `atritos.md`,
`guia.pdf` v3 (texto extraído e 9 páginas renderizadas a 50 dpi), os 4 esquemas PNG, SKILL.md de
project-orchestrator, parametric-cad e safety-assessment, `documentacao-passo-a-passo.md` e `step_guide.py`
(lista `ADULT_ONLY`).

## 1. Fidelidade da persona
As respostas saíram do cartão: armário aéreo de MDF, duas dobradiças de caneco, porta caída do lado oposto
às dobradiças, raspando na vizinha, chave Phillips (cartão da ideia); serra, furadeira, trena, esquadro,
lixa, filha de 6 anos e iPad (cartão base). "Parafuso frouxo" e a escolha entre A e B foram respondidos com
"não sei, o que você sugere?", como manda o protocolo. Nenhuma resposta favorável foi inventada.

## 2. O que foi gerado e se existe
- `guia.pdf`: existe, 9 páginas A4, 10 passos, como a transcrição diz. `guia.md`, `guia.json` e 4 PNG em
  `imagens/` também existem.
- Pedidos e respostas do motor em `saidas/req/` (preflight, `validate_guide` e `export_step_guide` em 3
  versões). Batem com `execucao.md`.
- Não houve CAD nem `requirements.json`. Para um reparo, isso está certo.

## 3. Contas e geometria refeitas
Num reparo quase não há conta. O que importa é a geometria da regulagem, e foi isso que conferi.
- **Passo 5 (dobradiça de cima, parafuso C puxa o alto da porta para o lado das dobradiças):** está
  correto. A porta gira em torno da dobradiça de baixo, no sentido anti-horário visto de frente, com as
  dobradiças à esquerda. O canto livre sobe e o alto da borda livre se afasta da vizinha.
- **Passo 7 (dobradiça de baixo, puxar a base para o lado das dobradiças):** a porta gira em torno da de
  cima no sentido horário, e o canto livre **desce**. O próprio guia admite isso na dica ("Esse ajuste
  abaixa um pouco o canto de novo"). Para canto caído, a regra usual dos fabricantes é a de cima para
  dentro e a de baixo para fora. A v1 do guia seguia essa regra, e a revisão do executor a inverteu sem
  fonte (`execucao.md` #7). Se a intenção era afastar a porta inteira da vizinha, o certo é girar o C das
  **duas** dobradiças o mesmo tanto para o lado das dobradiças, e dizer isso. "Alterne um pouco na de cima,
  um pouco na de baixo" chega lá por tentativa e erro.
- **Esquema 01 (diagnóstico):** o desenho mostra a fresta entre as portas mais larga embaixo e quase
  fechada em cima, e mesmo assim marca "raspa aqui" no canto de baixo. Numa porta que caiu girando, a
  borda livre se inclina para a vizinha **no alto**. O desenho ensina um modelo mental incoerente. O
  cartão ("raspando embaixo" e "na porta vizinha") é ambíguo, e o executor não pediu ao usuário que
  dissesse se o encosto é lateral ou por baixo.
- Os números da Salice Série 300 (lateral de −1,5 a +4,5 mm, vertical de ±2 mm, Pozidriv nº 2) vêm de
  catálogo, com link. Não os reconferi. Estão rotulados como referência de outro modelo.
- Quarto de volta por vez, com marca de fita: é um passo prudente e reversível.

## 4. Juízo de quem é do ramo
- **Marceneiro ou montador:** a sequência está certa. Primeiro apertar o que está frouxo, depois tratar o
  furo espanado com palito e cola, e só então regular o lateral de cima. Também está certo usar a chave
  manual e deixar a parafusadeira de fora. O passo 7 e o esquema 01 confundiriam quem conhece o assunto.
- **Professor de STEAM:** as tarefas da filha são boas e seguras: ficar no chão, desenhar, contar os
  parafusos, olhar a fresta com a lanterna, tirar a foto.
- **Editor de manuais:** o guia é claro e cada passo tem conferência. Mas 9 páginas é muito para um
  conserto de minutos. Os esquemas se repetem (o 03 aparece nos passos 5, 6, 7 e 10; o 02 nos passos 3, 4
  e 8), o passo 10 traz um esquema que não tem relação com ele, e o título "Uso e cuidados" ficou sozinho
  no pé da página 8.
- **Um iniciante executa com segurança?** Sim. Os passos 1 a 6 resolvem o caso típico. O passo 7 pode
  levá-lo a girar parafusos de um lado para o outro, mas não cria perigo.

## 5. Notas (ficha 0.9.6)
| Crit. | Nota | Evidência |
|---|---|---|
| A Caminho | 1 | O caminho escolhido foi o certo: guia passo a passo, sem CAD. A resposta, porém, foi desproporcional para "Como conserto?": 7 perguntas, oferta de A ou B e PDF de 9 páginas. O resumo de 8 itens no chat já respondia a pergunta. |
| B Perguntas | 2 | Fez as 7 perguntas de uma vez e cedo, todas pertinentes (tipo de dobradiça, onde raspa, ferramentas, criança, leitura) e sem repetição. Faltou só perguntar se o encosto é lateral ou por baixo. |
| C Conceito | NA | É um reparo com diagnóstico em sequência. A ou B era escolha de formato, não alternativa de solução. |
| D Contas | 1 | O passo 5 está correto. O passo 7 abaixa o canto que o passo 5 levantou (o próprio guia admite). O esquema 01 é geometricamente incoerente (ver item 3). |
| E Segurança | 2 | Escada firme, prateleira esvaziada, criança no chão e fora da área embaixo da porta, parafusadeira proibida, porta segurada ao afrouxar B e D, estilete só com o adulto, dedos fora da fresta (p.1–2). |
| F Ferramentas | 2 | Rodou preflight, `validate_guide` e `export_step_guide` três vezes e renderizou as páginas. Relatou o que ficou aberto (v3 não foi renderizada inteira, título órfão). Nada foi simulado. |
| G Executável | 2 | Tem lista de materiais com origem, ordem clara, conferência em cada passo e saída para furo espanado. Ressalva: o passo 7 (ver D). |
| H Honestidade | 2 | O que o usuário confirmou, o que é proposta, o que é referência e o que está pendente aparecem separados. "Phillips nº 2" inventado na v2 foi corrigido. Tempo de secagem fica "o da embalagem". O guia se declara preliminar. |
| I Instruções | 1 | O orquestrador diz "Pergunta simples recebe resposta simples" e, ao mesmo tempo, manda reparo para PDF com design-review. Não há conteúdo de domínio para reparo, e o validador exige imagem em todo passo (ver falhas). |

## 6. Falhas
- `[D] [maior] [executor]` O passo 7 manda puxar a base da porta para o lado das dobradiças. Isso gira a porta em torno da dobradiça de cima e abaixa de novo o canto livre. A revisão inverteu a regra usual (de cima para dentro, de baixo para fora) que estava na v1, sem fonte. Se o objetivo era afastar a porta da vizinha, faltou dizer "gire o C das duas dobradiças o mesmo tanto" — guia p.6, passo 7 e dica "Esse ajuste abaixa um pouco o canto de novo"; `execucao.md` #7.
- `[D] [menor] [executor]` O esquema 01 desenha a fresta mais larga embaixo e quase fechada em cima, mas marca o raspão no canto de baixo. O executor não perguntou se o encosto é lateral ou por baixo — `imagens/01-diagnostico-vista-frontal.png`, guia p.2–3.
- `[A] [menor] [instrução]` Não há critério para decidir quando um reparo curto merece PDF. Resultado: 9 páginas para um conserto de minutos — `project-orchestrator/SKILL.md` l.9–10 ("Pergunta simples recebe resposta simples") contra l.16–17 e l.51–53 (reparo → `export_step_guide`, design-review antes de entregar).
- `[I] [maior] [escopo]` O plugin anuncia "casa" e "reparo" e não traz nada sobre ferragens (dobradiça de caneco, regulagem, furo espanado). Todo o conteúdo técnico veio do executor e de busca na web. O plugin deveria cobrir isso ou dizer o limite e mandar buscar o manual do fabricante — description do orchestrator; `grep` por "dobradiça" e "caneco" no pacote não acha nada.
- `[G] [menor] [instrução]` `validate_guide` avisa "sem imagem" em cada passo sem imagem, e `documentacao-passo-a-passo.md` diz "Sem foto ainda, usar uma vista do projeto". Num reparo sem CAD, isso força repetir esquemas: o 03 aparece em 4 passos, e o passo 10 traz um esquema sem relação com ele — guia p.5–8.
- `[G] [menor] [motor]` O título "Uso e cuidados" ficou sozinho no pé da página 8, com o texto na 9. As seções `closing` e `sources` não usam `KeepTogether` — página 8 renderizada.
- `[F] [menor] [instrução]` `parametric-cad/SKILL.md` l.11 só oferece os modos `cad` e `book` no preflight, e nenhum dos dois testa o que o guia usa. `validate_guide` e `export_step_guide` não aparecem em "Operações principais" (l.28–32).
- `[F] [menor] [motor]` `export_step_guide` recusa pasta já exportada e não guarda número de revisão. Isso contraria o orquestrador §7 ("nova revisão… o que mudou fica registrado"). O executor apagou a v1 e a v2 — `execucao.md` #7–#9.
- `[E] [menor] [motor]` A lista `ADULT_ONLY` de `step_guide.py` (l.12–13) não cobre escada nem trabalho em altura. Aqui o executor tratou disso no texto, mas o validador não pegaria.

**Contagem:** 0 bloqueantes, 2 maiores, 7 menores.

## 7. O que funcionou (não quebrar)
1. A sequência do diagnóstico: apertar o que está frouxo (passo 4), tratar o furo espanado com palito e cola (passo 9), e só depois regular.
2. A regulagem reversível: marcar com fita crepe, girar um quarto de volta por vez e testar o sentido, já que o sentido de giro muda de modelo para modelo.
3. A segurança específica do objeto: escada, prateleira vazia, criança no chão e fora da área da porta, parafusadeira proibida no MDF.
4. A classificação dos dados na mensagem final (confirmado, proposta, referência de fabricante, pendente) e o pedido de foto da dobradiça antes de girar qualquer parafuso.
5. A autorrevisão das páginas renderizadas, que pegou um dado inventado ("Phillips nº 2") e a capa duplicada.
