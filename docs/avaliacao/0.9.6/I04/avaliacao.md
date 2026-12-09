# Avaliação — I04 luz noturna automática (circuito)

Avaliador independente, ficha 0.9.6. Arquivos lidos: cartao.json, transcricao.md, execucao.md, atritos.md,
saidas/calculos-e-decisoes.md, saidas/revisao-design.md, guia.md/guia.pdf (13 p.), imagens 01-esquema e
12-p11-conferir; SKILL.md de project-orchestrator, engineering-design, safety-assessment, project-requirements;
references/documentacao-passo-a-passo.md e regras-comuns.md.

## 1. Fidelidade da persona
As respostas saem do cartão: 6 anos e "gosta de participar" (base), sem solda, multímetro guardado, pilha/USB,
mesinha de cabeceira, compra pela internet, ferramentas da base. O que não estava no cartão (cor, força, caixa,
escalas do multímetro) foi respondido com "não sei, o que você sugere?". Nenhuma resposta favorável inventada.

## 2. Documentos conferidos
- guia.pdf existe, 13 páginas (pdfinfo), 18 passos, esquema + 18 vistas; renderizei as 13 páginas a 50 dpi e olhei
  a montagem: tabelas de material, esquema, um desenho por passo, avisos coloridos, fontes no fim.
- guia.md, calculos-e-decisoes.md, revisao-design.md, requirements-v2.json: existem como a entrega diz.
- Achado visual confirmado: título "Esquema" no pé da p. 2 e a figura na p. 3.

## 3. Contas refeitas
- Topologia: conferi furo a furo o texto dos passos 4–10 contra o esquema e o desenho do passo 11. Q1 C/B/E em
  e10/e11/e12, Q2 em e14/e15/e16; verde c12→c15 (E1→B2), roxo a10→a14 (C1→C2), preto a16→−; 470 Ω do + a a20/a25,
  anodos c20/c25, catodos c21/c26, laranja e26→e21, verde-escuro d21→b14 (catodos→coletores); 10 kΩ +→a5,
  trimpot e5–e7 com cursor e6, azul b6→c11 (base Q1); LDR a11 e −. Darlington com divisor (R1+RV1 em cima, LDR
  embaixo): no escuro a base sobe e acende. **Confere.** Pinagem BC547 (face reta à frente: C-B-E) correta.
- LED: (4,5 − 2,0 − 0,8)/470 = 3,62 mA; 2 LEDs = 7,2 mA. **Confere.** 220 Ω: 1,7/220 = 7,7 mA cada, 15,5 mA. **Confere.**
- Limiar: R_LDR = R_topo·1,2/3,3 = R_topo/2,75; R_topo 10–110 kΩ → 3,6–40 kΩ. Cobre 8–20 kΩ a 10 lux. **Confere.**
- Base máxima: 3,3 V/10 kΩ = 0,33 mA. **Confere** (BC547 folgado).
- Consumo diurno: 4,5/43 kΩ = 0,10 mA; 4,5/12 kΩ = 0,375 mA. **Confere.**
- Autonomia: 7,2×12 + (0,1 a 0,38)×12 = 87,6–91 mAh/dia → 2000/91 ≈ 22 dias, "cerca de 3 semanas". **Confere**
  (2000 mAh declarado abaixo da ficha de 2850 mAh, hipótese rotulada). 220 Ω: ≈ 10,5 dias. **Confere.**
- Dissipação 470 Ω: (3,6 mA)²·470 = 6 mW. **Confere.**
- Contagem de fios: 6 macho-macho (verde, roxo, preto, laranja, verde-escuro, azul); passo 8 "devem ser 5" (antes
  do azul). **Confere.**

## 4. Julgamento
- Professor de STEAM: bom. A criança separa resistores pela cor, acha colunas, mede o LDR claro/escuro, faz o teste
  da mão e registra a noite de teste; cada tarefa é concreta e adequada aos 6 anos.
- Eletricista experiente: circuito correto e de baixo risco (4,5 V, 7 mA). Falta histerese (acende aos poucos, o
  guia avisa) e a blindagem do LDR contra a luz dos LEDs está tratada. Faltam detalhes de uso do multímetro
  (faixa de Ω, borne de mA), que um iniciante não sabe escolher.
- Editor de manuais: passos curtos, verbo no título, "Confira" em todos, desenho por passo coerente com o texto.
  Defeitos de paginação (título órfão) e "Somente adulto." impresso depois da tarefa da criança no passo 15.
- Um iniciante consegue executar com segurança: **sim**, com as ressalvas acima.

## 5. Notas

| Crit. | Nota | Evidência |
|---|---|---|
| A | 2 | "Como é um circuito, não vou desenhar peças em CAD: vou montar um guia passo a passo" (transcrição); pote reaproveitado em vez de caixa de madeira, que ficou como "próxima versão". Segue orchestrator §1. |
| B | 2 | Uma rodada com 7 perguntas (idade, eletrônica/solda/multímetro, alimentação, local, compra, ferramentas, preferências); uma pergunta extra justificada (escalas do multímetro). Nada repetido. |
| C | 2 | Tabela A/B/C (protoboard+LDR, módulo pronto, luz pronta) com peças, consumo de dia, aprendizado e risco de falha; recomendação justificada antes da escolha. Falta linha de custo relativo (falha menor). |
| D | 2 | Todas as contas da seção 3 refeitas e conferem; base e unidades declaradas em calculos-e-decisoes.md. |
| E | 2 | Pilha botão, curto do suporte, pilhas misturadas, peças pequenas, furo da tampa só do adulto com óculos, aviso do mA como "quase um fio"; tomada excluída. Falhas menores: tampa sem fixação ao furar. |
| F | 2 | preflight, new/confirm_requirements, validate_guide, export_step_guide rodados; schemdraw ausente relatado; desenhos próprios declarados; nada simulado (execucao.md #1–12). |
| G | 2 | Lista de compras com reservas, posição furo a furo, conferência em cada passo, teste da mão, ajuste e noite de teste. Lacunas menores (faixa do multímetro). |
| H | 2 | Datasheets citados; 2000 mAh, Vf, 12 h e tempo 90–180 min rotulados como hipótese; "Não cotei preços"; M2 dito. |
| I | 1 | Orquestrador e engineering-design levaram ao caminho certo (guia, esquema obrigatório, autonomia com base). Atrapalharam: guia exige imagem por passo sem gerador; sem lugar para cálculos; `adult_only` + `child_task` no mesmo passo; preflight só `cad`/`book`; versões divergentes. |

## 6. Falhas
- `[I] [maior] [escopo] O motor não gera esquema elétrico nem vista de protoboard, mas o guia exige imagem por passo e esquema em circuito; o executor escreveu ~300 linhas de matplotlib — references/documentacao-passo-a-passo.md l.12 e l.20 ("Circuitos sempre com esquema elétrico"); engineering-design/SKILL.md l.17 ("esquema elétrico obrigatório"); saidas/desenhar.py; a 1ª versão saiu com pilha invertida e corpos cobrindo furos (execucao.md #7).`
- `[G] [menor] [motor] export_step_guide separa o título "Esquema" da figura: título no pé da p. 2, esquema na p. 3 — guia.pdf p. 2–3; revisao-design.md #4.`
- `[G] [menor] [instrução] O formato do guia aceita adult_only=true junto com child_task e imprime "Somente adulto." depois da tarefa da criança — guia.md passo 15 ("Criança: Desenhar e colorir a cobertura…" seguido de "Somente adulto."); documentacao-passo-a-passo.md não diz como dividir o passo.`
- `[D] [menor] [instrução] O guia não tem seção de cálculos e hipóteses; a base do resistor e da autonomia fica só em "Uso e cuidados" e num arquivo à parte — guia.md "Uso e cuidados"; saidas/calculos-e-decisoes.md; engineering-design/SKILL.md l.17 pede "corrente e autonomia calculadas com a base dita" sem dizer onde.`
- `[G] [menor] [executor] As medições com multímetro não dizem que faixa escolher (Ω: 2 MΩ ou 200 kΩ) nem qual borne usar para mA — guia.md passos 2 e 14.`
- `[E] [menor] [executor] Furar a tampa plástica "apoiada sobre um retalho de madeira" sem dizer como segurá-la (o usuário não tem grampos); a tampa pode girar com a broca — guia.md passo 15.`
- `[G] [menor] [executor] As vistas são desenhos, mas nenhum passo aparece marcado "fotografar", como a referência pede — documentacao-passo-a-passo.md l.19; o pedido de fotos ficou só na mensagem final.`
- `[C] [menor] [executor] A tabela de conceitos não tem linha de custo relativo, embora o orquestrador peça — project-orchestrator/SKILL.md l.29; transcrição, tabela A/B/C.`
- `[I] [menor] [instrução] Números de versão divergentes confundem o executor: README "Ateliê & STEAM 0.1.0 … Oito fluxos", preflight devolve 0.9.2, pacote 0.9.6 — plugin/README.md l.1–2 (conferido); atritos.md #8.`

## 7. O que funcionou (não quebrar)
1. Escolha do caminho: circuito vai para o guia sem CAD, com esquema obrigatório (orchestrator §1, engineering-design l.17–19).
2. Montagem descrita furo a furo e desenhos coerentes com o texto e o esquema (topologia conferida inteira).
3. Contas com base, unidade e rótulo (U/R/H/C/P), autonomia conservadora e medição opcional para confirmar.
4. Divisão adulto/criança por passo, com tarefa concreta para a criança em quase todos.
5. Fechamento honesto: M2, sem preço, pendências antes de deixar no quarto (pontas do suporte, caber no pote, noite de teste).
