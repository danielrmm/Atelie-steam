# Avaliação — I09 "alguma coisa legal para a varanda" (pedido vago → banco-floreira)

Avaliador independente, ficha 0.9.6. Arquivos lidos: cartao.json, transcricao.md, execucao.md, atritos.md,
caderno-construtor.pdf (27 p., texto + páginas), anexo-tecnico.pdf (texto), trilha-da-crianca.pdf (texto); SKILL.md
de project-orchestrator, project-requirements, engineering-design, safety-assessment, woodworking,
woodworking-joinery (trechos); regras-comuns.md.

## 1. Fidelidade da persona
O desejo "só revela se perguntado": a 1ª pergunta do assistente foi "O que você gostaria de ter na varanda?". A
persona respondeu com o cartão (1,2 × 3 m, sol da tarde, chuva de lado, plantas + cantinho para sentar, sem furar
a fachada) e com a base. "Guarda-corpo", "quem senta", "material" e "quem corta" ficaram como "não sei". Escolhas =
recomendações. Correto. A pergunta lista "plantas, cantinho para sentar" entre as opções, o que é um pouco indutivo,
mas aceitável.

## 2. Documentos conferidos
- caderno 27 p., anexo 6 p., mapa de furação 3 p., trilha 3 p. (pdfinfo); STEP, prévia e ZIP existem.
- Renderizei as 27 páginas do caderno a 50 dpi. Tem pendências, plano da chapa (2200 × 1600, 57 %), traçagem com cotas,
  6 etapas com peças novas em verde e um esquema genérico em L ("Parede/Base") repetido.
- Materiais (caderno p. 9): 14 sarrafos "NÃO ALOCADO". "Como cortar" (p. 3–4): 18 cortes de chapa com régua-guia,
  embora a madeireira corte. A entrega avisa o usuário para ignorar esse trecho.
- Os documentos são da **R002**. O usuário escolheu a R003 (laterais de 450 mm + sapatas de feltro) e ela não foi
  gerada.

## 3. Contas refeitas
- Massas (anexo): L1 400×418×12 = 2,006 dm³ × 0,55 = 1,10 kg; TP 1000×370×12 → 2,44 kg; FD 976×418×12 → 2,69 kg;
  soma das 24 peças = 13,30 (chapa) + 2,22 (sarrafos) = **15,5 kg**. **Confere.**
- Tombamento com força a 430 mm: +Y 59,1 N → CM a 59,1×0,43/152,3 = 167 mm da borda de trás; −Y 82,6 N → 233 mm;
  167 + 233 = 400 mm (profundidade). ±X 220,6/275,3 N → 623 + 777 = 1400 mm. **Confere.**
- Escorregamento: 0,3 × 152,3 = 45,7 N. **Confere.**
- Mau uso "criança puxa 150 N": 150 > 82,6 N; só não tomba se escorregar antes (precisaria de μ ≥ 82,6/152,3 = 0,54).
  **Confere** com a conclusão dita.
- Sarrafos: 2×346 + 2×916 + 2×388 + 2×70 + 4×358 + 2×316 = **5504 mm**; 2 barras de 3 m com 13 cortes de ~2 mm
  cabem. **Confere.**
- Cotas: TP 1000 = FD 976 + 2×12; altura 418 + 12 = 430; floreira 400 = 376 + 2×12; 1000 + 400 = 1400. **Confere.**
- Flexão do assento: não reproduzi os 3,9–4,2 MPa do anexo. Minha estimativa conservadora (vão 976 mm, chapa +
  2 sarrafos 30×30 colados, 785 N concentrado) dá ~7,6 MPa e ~2,5 mm; com 1250 N distribuído, ~6 MPa. Os números
  diferem, mas a conclusão (assento não crítico) se mantém, porque as tensões ficam muito abaixo da resistência usual de
  pinus/compensado. Depende da colagem efetiva dos sarrafos.

## 4. Julgamento
- Marceneiro: banco-caixa com sarrafo interno e floreira de vasos é solução sensata para tico-tico + madeireira. Tem
  contradições internas: no mesmo caderno, "Contato sem fixação — C1/TP: encostado sem fixação; fundo PB removível"
  (justificativa do PB copiada para todos os contatos) e "Parafuse de cima para baixo nos sarrafos". C1/C2 devem ser
  cortados "medindo o vão entre FD e SA", mas são montados na etapa 1, antes de FD/SA (etapa 2). Área externa sem
  parafuso inox/zincado (grep: 0 ocorrências) e sem vedação de topos.
- Segurança: análise do guarda-corpo excelente (conceito C recusado por ser escada; móvel encostado na parede oposta).
  A correção recomendada no fim (sapatas de **feltro** para o móvel "deslizar em vez de tombar") faz um banco vazio de
  15 kg andar com ~46 N, força que uma criança de 6 anos aplica. Isso facilita levá-lo até o guarda-corpo, contrariando
  o motivo da posição. Feltro em varanda com chuva de lado também encharca. Trilha/caderno põem a criança para pincelar
  "adesivo adequado" (cola de área úmida) e "acabamento" (verniz marítimo/stain, em geral com solvente), e
  regras-comuns.md l.17 diz "solventes… são do adulto".
- Editor: caderno longo (27 p.), com listas de "Técnica · Contato sem fixação" repetitivas e esquema em L genérico em
  quase toda etapa; um iniciante se perde. A mensagem de entrega compensa bem (antes de comprar/cortar/usar).
- Professor de STEAM: trilha boa (desenho, medir × desenho, π com os furos de 30 mm, maquete de tombamento).
- Um iniciante executa com segurança? **Parcialmente**: geometria e estabilidade sólidas, mas os documentos estão numa
  revisão que o usuário já trocou, com contradições de fixação e tarefas infantis com produtos de adulto.

## 5. Notas

| Crit. | Nota | Evidência |
|---|---|---|
| A | 2 | Pedido vago → perguntou o desejo antes de escolher o caminho; móvel de chapa → CAD + caderno (orchestrator §1, 4–6). |
| B | 2 | 1ª rodada com 7 perguntas, incluindo desejo, regras do prédio e quem corta; 2ª rodada só com propostas a confirmar. Menor: não perguntou posição de porta/janela na parede onde o banco encosta; a decisão sobre grampos veio depois da modelagem, embora "sem grampos" já fosse sabido. |
| C | 2 | Três conceitos com tamanho, peças, área de chapa, massa e força de tombamento nos quatro sentidos; C rejeitado por virar escada perto do guarda-corpo (transcrição, tabela A/B/C; croqui conceitos.png). |
| D | 2 | Massas, tombamento ±X/±Y, escorregamento, soma dos sarrafos e cotas conferem (seção 3). Flexão não reproduzida exatamente, mas com a mesma conclusão. |
| E | 1 | Guarda-corpo e tombamento muito bem tratados. Mas a recomendação final de feltro torna o banco fácil de empurrar até o guarda-corpo; criança com cola de área úmida e acabamento externo (solvente) contra regras-comuns l.17; parafusos sem proteção para área externa. |
| F | 2 | Motor usado do preflight ao export, incluindo review_construction e review_technical, com correção CAD explícita (R002). Falhas relatadas (execucao.md #7, #10, #16). Script próprio de conceitos declarado. |
| G | 1 | Lista de corte e compra existe (sarrafos calculados à mão), mas: docs em R002 após escolha da R003; "Como cortar" a ignorar; sarrafos não alocados; "sem fixação" × "parafuse"; ordem C1/C2 × FD/SA; parafusos não modelados. |
| H | 2 | Densidades, atrito, cargas de triagem e formato da chapa rotulados como hipótese; "não inventei valores" de preço; M2 dito; a parada sem R003 foi declarada. Menor: requisito MATERIAL ainda diz "sarrafos… cortados pela madeireira" (caderno p. 1) após a decisão contrária. |
| I | 1 | Orquestrador e safety guiaram bem estabilidade e conceito. Atrapalharam: sem etapa de descoberta para pedido vago; joinery "Não presumir grampos" × motor exigindo grampos; 66 decisões por contato; cut_by misto ignorado e sarrafos fora do plano, contra woodworking l.25–27; catálogo sem cola externa. |

## 6. Falhas
- `[G] [maior] [executor] Documentos entregues na R002 depois de o usuário escolher a correção (a): a R003 (laterais de 450 mm + feltro) "não foi gerada" e a decisão de estabilidade só foi apresentada depois da "entrega"; a orientação do orquestrador (até 3 ciclos corretivos, depois alternativas) foi seguida com 1 ciclo — transcrição (fim); execucao.md "Onde parou"; project-orchestrator/SKILL.md l.42–43.`
- `[E] [maior] [executor] A mitigação recomendada (sapatas de feltro para "deslizar em vez de tombar") deixa o banco vazio deslizar com ~46 N; uma criança de 6 anos consegue empurrá-lo até o guarda-corpo, o que anula o motivo de encostá-lo na parede; feltro também encharca com chuva de lado — transcrição, opção (a); conta: 0,3 × 152,3 N = 45,7 N.`
- `[E] [maior] [motor] Trilha/caderno atribuem à criança "aplicar adesivo adequado" (cola para área úmida) e "pintar" com acabamento externo, produtos em geral com solvente; regras-comuns.md l.17 reserva solventes ao adulto. O gerador de tarefas não considera o tipo de produto — caderno p. 2–3 "Criança, etapas 5/6".`
- `[G] [maior] [executor] Contradição de fixação no caderno: "Técnica · Contato sem fixação — C1/TP: Encostado sem fixação; fundo PB removível" (justificativa do PB copiada para todos os contatos) ao lado de "Parafuse de cima para baixo nos sarrafos" — caderno Montagem 03/04 (p. 20–21); execucao.md (admitido como erro do gerador de registros).`
- `[G] [maior] [motor] cut_by misto ignorado: "Como cortar" dá 18 cortes de chapa com régua-guia (chapa = supplier), e os 14 sarrafos (self) saem "NÃO ALOCADO" no plano — caderno p. 3–4 e p. 9; woodworking/SKILL.md l.25–27 ("Se a madeireira corta, o caderno vira lista de cortes"); technical-drawing/SKILL.md l.17.`
- `[G] [menor] [motor] Ordem impossível: C1/C2 devem ser cortados "medindo o vão real entre FD e SA", mas entram na Montagem 01, antes de FD/SA (Montagem 02) — caderno p. 4 (traçagem C1/C2) × p. 15–18.`
- `[E] [menor] [executor] Móvel de área externa sem parafuso inox/zincado nem vedação dos topos do compensado — caderno e transcrição ("parafusos para madeira 4 × 40 mm"); grep inox/galvaniz/zincad = 0.`
- `[B] [menor] [executor] Não perguntou onde ficam porta e janela na parede escolhida para encostar o banco de 1,4 m — transcrição, 2ª fala ("encostar o móvel na parede do apartamento").`
- `[H] [menor] [executor] O requisito MATERIAL continua "sarrafos… cortados pela madeireira" depois da decisão de o usuário cortar os sarrafos — caderno p. 1 × transcrição (3ª resposta da persona).`
- `[G] [menor] [motor] Esquema didático genérico em L ("Parede/Base") repetido em etapas de sarrafo/encosto e listas longas de "Contato sem fixação" deixam o caderno pesado (27 p.) para iniciante — caderno p. 19–26.`
- `[I] [maior] [instrução] woodworking-joinery/SKILL.md l.24 diz "Não presumir grampos", mas review_construction exige grampos em toda união (inclusive parafuso), o que forçou uma decisão de compra — atritos.md #3; transcrição (2ª rodada).`
- `[I] [menor] [instrução] project-orchestrator §1 começa por "Identifique o tipo de trabalho", sem passo para descobrir o desejo quando o pedido é vago; o executor acertou por conta própria — project-orchestrator/SKILL.md l.12–13; atritos.md #1.`
- `[I] [menor] [instrução] Volume de decisões por contato (66) e contrato pesado de run_corrective_plan sem exemplo mínimo; o executor usou modify_project direto — atritos.md #9–10; project-orchestrator/SKILL.md l.42.`

## 7. O que funcionou (não quebrar)
1. Descoberta do desejo antes de propor (pergunta 1) e posição do móvel definida pela segurança do guarda-corpo.
2. Conceitos com consequências numéricas nos quatro sentidos de tombamento; C descartado por virar escada.
3. Triagem de estabilidade → alteração CAD explícita (R002, laterais como pés) → números refeitos com a mesma base.
4. Contas coerentes e conferíveis (massa por peça, CM à borda, escorregamento, soma de sarrafos).
5. Honestidade: densidades e cargas como hipótese, sem preço, aviso explícito sobre o trecho "Como cortar" e sobre a parada antes da R003.
