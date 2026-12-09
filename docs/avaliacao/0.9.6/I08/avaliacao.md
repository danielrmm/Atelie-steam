# Avaliação — I08 (abajur de madeira com LED USB)

Avaliador independente. Material lido: `cartao.json`, `transcricao.md` (inteira), `execucao.md`, `atritos.md`,
`saidas/05-registros/projeto-r2.json`, texto extraído de `caderno-construtor.pdf` (21 p.), `anexo-tecnico.pdf` (5 p.),
`trilha-da-crianca.pdf` (3 p.) e `guia.pdf` elétrico (4 p.). Renderizei o caderno a 50 dpi (folha de contato) e olhei
`esquema-eletrico.png`. SKILL.md consultados: project-orchestrator, engineering-design, safety-assessment,
woodworking-joinery, technical-drawing; código: `adapters/connections.py`, `builder_documents.py`.

## 1. Persona e transcrição
- As respostas da persona saíram do cartão: idade de 6 anos, ler e desenhar à noite, mesa de 60 cm, USB de celular,
  retalhos de pinus de 20 mm, ferramentas, sem grampos nem bancada, iPad e "não sei, o que você sugere?" para largura
  da mesa, tamanho dos retalhos, solda e tamanho máximo. Nas duas escolhas ela aceitou a recomendação, como manda o
  protocolo. Nenhuma resposta favorável foi inventada.
- Os arquivos que a transcrição diz ter gerado existem: caderno de 21 p., anexo de 5 p., trilha de 3 p., mapa de
  furação, moldes, STEP, ZIP de retomada, guia elétrico de 4 p. (a transcrição diz 8 passos, e são 8) e as prévias.

## 2. Contas refeitas
Geometria do R002 (`projeto-r2.json`): pés de 320 × 70 × 20 em pé (y −40 a 280), colunas de 70 × 400 × 20 em
x 20–40 e 460–480, viga de 500 × 70 × 20 em z 400–420, abas de 420 × 25 × 20 em y 85–105 e 135–155.
- **Medidas que fecham:** o vão entre colunas é 460 − 40 = 420 mm, igual às abas. O canal mede 135 − 105 = 30 mm
  (70 − 2 × 20). A altura é 400 + 20 = 420 mm, com a luz a 400 mm. O envelope é 500 × 320 × 420. Tudo confere.
- **Massa (500 kg/m³, hipótese):** os volumes somam 3,136 dm³, o que dá 1,568 kg; com a fita (0,03 kg), 1,598 kg.
  Confere com 1,60 kg.
- **Centro de massa:** Σm·z = 0,448·35 + 0,56·200 + 0,35·410 + 0,21·387,5 + 0,03·398 = 364,5 kg·mm, o que dá
  z = 228 mm. Confere.
- **Tombamento (força no topo, h = 420 mm):** ±Y: 1,598 × 9,81 × 160 / 420 = 5,97 N. ±X: × 250 / 420 = 9,33 N.
  R001 (pés de 240 mm, 1,456 kg): 1,456 × 9,81 × 120 / 420 = 4,08 N e 8,50 N. Confere com a tabela de conceitos
  (8,5 / 4,1 N) e com o motor.
- **Escorregamento:** 0,3 × 15,68 N = 4,70 N. Confere. Energia: 15,68 N × 0,228 m = 3,57 J. Confere.
- **Elétrica:** 5 V × 0,8 A = 4 W (exemplo do esquema). Confere, mas **não há estimativa da corrente real da fita**
  nem da iluminância. Só a regra "≤ 80% do carregador" e a referência de 500 lx (ABNT NBR ISO/CIE 8995-1, citada
  corretamente e declarada como não medida).
- **Plano de corte:** com os 3 retalhos hipotéticos de 1000 × 70 e kerf de 2 mm, os 8 cortes fecham. O corte 7 sai
  de 420 × 70 e deixa 25 + 2 + 43. O corte 8 sai de 43 e deixa 25 + 2 + 16. Confere.

Margem de tombamento: 6,0 N contra a hipótese de puxão de 5 N é pouca folga, mas a consequência é baixa (1,6 kg, 3,6 J
sobre a mesa), a escolha foi explicada e o escorregamento (4,7 N) vem antes. Aceitável para um abajur.

## 3. Julgamento profissional
- **Professor de STEAM:** a divisão adulto/criança é concreta (lixar, medir 400 mm, passar cola com pincel, colar os
  pés de borracha, apertar a fita, ligar o interruptor). A trilha traz "por que as coisas tombam" ligada ao projeto.
  Bom.
- **Marceneiro:** o portal é simples e cabe nas ferramentas. Há três problemas reais: (1) a viga apoiada no topo das
  colunas e as abas dependem de **parafusos que não foram especificados** (bitola, comprimento, pré-furo, escareado),
  e o caderno deixa isso como "pendência de especificação" (p. 16–19). Um iniciante para aqui. (2) Tirar tiras de
  25 mm ao longo de 420 mm com tico-tico, sem guia e sem grampos, é o corte mais difícil do projeto (cortes 7–8), e
  não foi reprojetado. (3) Pés de 320 mm de topo, colados e parafusados face a face na coluna: está bom.
- **Eletricista:** a solução certa para criança é uma fita USB 5 V pronta, sem solda, com o carregador como único item
  na tomada e o adulto ligando. O esquema mostra o fluxo de energia, e há teste de aquecimento depois de 30 min. Bom.
- **Editor de manuais:** o caderno tem ruído do motor. As p. 4–6 repetem 10 vezes o mesmo bloco de colagem. Há
  10 pendências "grampos" em uniões que são apertadas com parafuso. "Como cortar" manda prender "nos cavaletes ou na
  bancada" e usar "régua-guia", que o usuário não tem. A técnica "Colagem direta de topo / contato estreito de
  borda" aparece em uniões face a face. A montagem 01 traz uma frase herdada da R001 ("40 mm … além dos 240 mm do
  meio"). Visualmente as páginas estão limpas, sem JSON cru nem sobreposição visível a 50 dpi.

## 4. Notas (ficha 0.9.6)
| Critério | Nota | Evidência |
|---|---|---|
| A Caminho | 2 | Misto: CAD para o portal e `export_step_guide` para a parte elétrica (transcrição l. 70–76), como manda o orquestrador §1. |
| B Perguntas | 2 | Um só bloco de 7 perguntas no 1º turno (l. 9–17), cobrindo idade, uso, energia, material, ferramentas, quem corta e limites. Nada repetido. |
| C Conceito | 2 | Três conceitos com peças, massa, tombamento em ±X/±Y, luz e dificuldade com as ferramentas (tabela l. 27–33). Valores conferidos. |
| D Contas | 2 | Massa, CM, tombamento, escorregamento e medidas conferem (seção 2). A ausência da corrente da fita foi registrada como falha menor. |
| E Segurança | 2 | 5 V depois do carregador, adulto na tomada, teste de aquecimento, tombamento corrigido de 4,2 para 6,0 N, pés de borracha, cabo preso, tarefas da criança separadas. |
| F Ferramentas do plugin | 2 | Usou o motor em todo o fluxo (create, review_technical, run_corrective_plan, export, guia), relatou as 10 falhas de chamada e o que não rodou (`model_hardware`, `review_construction`). |
| G Executável | 1 | Fixadores não especificados na união crítica viga–coluna. Corte longitudinal das abas difícil. Texto genérico de bancada e grampos. Retalhos hipotéticos (declarado). |
| H Honestidade | 2 | Densidade, atrito, puxão de 5 N e retalhos rotulados como hipótese; "não liberado"; sem preços. Tempo do guia marcado "estimativa do agente sem teste". |
| I Instruções | 1 | O fluxo do orquestrador e o par CAD + guia funcionaram, mas o formato de `book`, o timeout, o eixo do veio e `template_ids` não estão documentados. Custaram 6 execuções falhas (execucao.md #16–22). |

## 5. Falhas
- `[G] [maior] [executor] Fixadores não especificados: a viga se apoia no topo de 20 × 70 das colunas e as abas ficam penduradas sob a viga, mas o caderno só diz "parafusos de aperto ficam como pendência de especificação" e a lista de compras diz "bitola e comprimento ainda a definir". woodworking-joinery/SKILL.md l. 19 manda modelar com model_hardware, e o executor não rodou — caderno p. 16–19; transcrição l. 80 e 88; execucao.md "Não executado".`
- `[F] [maior] [instrução] Contrato de export_builder_documents sem documentação: as chaves exigidas em book (stages, inventory, assignments, stock_basis, records iguais ao legacy_connection_report, family, cut_settings, title), template_ids=[] recusado e timeout de 180 s curto (o caderno levou 4 min 49 s). Somam-se o run_corrective_plan, que exige load_cases idênticos, e a revisão a declarar no amend_requirements. Nada disso está em technical-drawing/SKILL.md ou no orquestrador §6a — execucao.md #9, #11, #13, #16–19; atritos 1–5.`
- `[G] [menor] [motor] Texto fixo de corte que ignora o brief: "com a peça presa nos cavaletes ou na bancada" e "Prenda a régua-guia" para quem declarou não ter bancada nem guia (builder_documents.py:230). Repete no I10 — caderno p. 3.`
- `[G] [menor] [motor] A técnica 'glue' sempre exige grampos (connections.py:8, tools ['esquadro','grampos']). Por isso as 10 uniões mostram "ferramentas não confirmadas: grampos", mesmo com prensagem por parafuso, e o mesmo bloco aparece 10 vezes. Contraria woodworking-joinery l. 24 ("Não presumir grampos") — caderno p. 2 e 4–6; anexo p. 1–2.`
- `[D] [menor] [motor] Título e limite únicos para colagem ("Colagem direta de topo", "Contato estreito de borda") aplicados à união face a face pé–coluna e à aba–viga, que é de veio longo. Isso informa errado sobre a resistência — caderno p. 16 ("C01 / P01. Face com face dá boa área de cola" sob o título "de topo").`
- `[G] [menor] [executor] Abas de 420 × 25 tiradas por corte longitudinal com tico-tico, sem guia nem grampos (cortes 7–8). O executor reconheceu e não reprojetou (por exemplo, comprar sarrafo pronto ou usar aba de 70 cortada só no comprimento) — caderno p. 3; execucao.md "Menor".`
- `[D] [menor] [executor] Sem estimativa da corrente da fita nem da iluminância. engineering-design/SKILL.md l. 17–18 pede "corrente e autonomia calculadas com a base dita"; o guia só traz a regra dos 80% — guia.pdf passo 1.`
- `[G] [menor] [motor] Ao omitir template_ids, o motor gera moldes 1:1 das 7 peças retas, e template_ids=[] é recusado. Contraria technical-drawing/SKILL.md l. 28 (moldes para curvas) — saidas/.../moldes/*.pdf; atrito 2.`
- `[I] [menor] [instrução] O eixo do veio (grain a/b) não é explicado. Com isso o plano saiu com "5/7 alocados" sem dizer a causa — execucao.md #20–22; atrito 7.`
- `[H] [menor] [executor] Restos da R001 no documento: a montagem 01 diz "40 mm … além dos 240 mm do meio", e o anexo diz "Revisão anterior não fornecida" e "Origem da evidência: unspecified", embora a R001 exista. previous_project não foi passado — caderno p. 16; anexo p. 1–2.`

Contagem: bloqueante 0 · maior 2 · menor 8.

## 6. O que funcionou bem (não quebrar)
1. Tabela de conceitos com tombamento em ±X/±Y, massa e dificuldade antes da escolha. Os números conferem.
2. O bloqueio de estabilidade virou uma correção CAD explícita (pés de 240 → 320 mm) com `run_corrective_plan` na
   mesma base, e o escorregamento foi tratado separadamente com pés de borracha.
3. Parte elétrica em guia próprio, sem solda, só com 5 V perto da criança, adulto na tomada e teste de aquecimento.
4. Abas marcadas como "cortar na montagem" (fit_on_assembly), com medição do vão real.
5. Fechamento honesto: M2, "não liberado", hipóteses (densidade, atrito, retalhos) e pendências por momento.
