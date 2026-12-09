# Avaliação — I03 (caixa de brinquedos com rodinhas sob a cama)

Avaliador independente, ficha 0.9.6.

Fontes:
- `cartao.json`, `transcricao.md`, `execucao.md`, `atritos.md`;
- `saidas/*.pdf`: texto extraído; caderno de 26 p. e anexo p. 1–3 renderizados a 40 dpi e olhados;
- `saidas/previas/`;
- SKILL.md do pacote.

## 1. Cartão × transcrição
As respostas da persona saíram do cartão:
- vão de 22 × 140 × 190 cm;
- brinquedos, blocos e pelúcias;
- "não sabe que tipo; aceita sugestão" para as rodas;
- "compraria; prefiro que a madeireira corte as peças grandes";
- ferramentas e orçamento da base.

O que o cartão não diz (por onde sai, se alguém senta, tipo de piso) recebeu "não sei, o que você sugere?". O executor propôs e marcou como proposta. A persona aceitou o pacote recomendado. Não houve resposta favorável inventada.

A ficha do rodízio (Worker 40 mm, 60 mm de altura, 40 kg) veio de busca na web feita pelo executor (`execucao.md` 3). Está rotulada como fonte externa a conferir. Não a verifiquei: a avaliação é só local.

## 2. Os arquivos existem?
Sim:
- `saidas/`: caderno (26 p.), anexo (7 p.), trilha (3 p.), STEP e 6 prévias PNG;
- `saidas/CAIXA-CAMA-I03-R001-construtor/`: mapa de furação, molde L01 e ZIP de retomada.

A transcrição chama `moldes/L01.pdf` de "molde do rasgo do puxador". Na verdade, é a frente inteira em 6 folhas A4.

## 3. Contas refeitas
**Cadeia de altura.**
- 220 − 20 (folga) − 60 (rodízio) = 140 mm de madeira.
- 140 = 12 (fundo) + 128 (parede).
- Envelope de 200 mm com o rodízio, dentro de 220 mm. **Fecha.**

**Planta e volume útil.**
- Frente e traseira com 900 mm; laterais com 600 − 2 × 12 = 576 mm.
- Interior: 876 × 576 × 128 mm = 64,6 L. **Confere** (~65 L).
- Sarrafos de fundo: 876 − 2 × 20 = 836 e 576 − 2 × 20 = 536. **Confere.**

**Massa.**
- Painéis: (540 000 + 230 400 + 147 456) mm² × 12 = 11,0 dm³ × 550 kg/m³ = 6,06 kg.
- Sarrafos: 3256 mm × 400 mm² × 500 kg/m³ = 0,65 kg.
- Total: 6,7 kg sem rodízios. **Confere** (anexo: 6,68 kg; conceito: ~7,1 kg com rodízios).

**Tombamento −Y/+Y no topo (200 mm).**
- 6,68 × 9,81 × 0,300 / 0,200 = 98 N. **Reproduz** o motor (98,7 N).
- O polígono é o fundo inteiro, mas o apoio real são os rodízios, recuados. Isso superestima o valor; a ordem de grandeza não muda. Com rodízios giratórios, a caixa rola antes de tombar, como a entrega diz.

**Centro de massa.**
- A tabela do anexo dá Z = 94 mm. Minha conta: fundo a ~66 mm, paredes a ~136 mm, média ≈ 95 mm do chão. **Confere.**
- O mesmo anexo diz "centro de massa a 34 mm do chão", medido no plano do fundo. É contradição interna do documento.

**Puxador.**
- Recorte de 130 × 32 mm, de 82 a 114 mm da base, em parede de 128 mm.
- Sobra uma ponte de 14 mm de madeira sobre o rasgo.
- Com 50 N de puxão: M = 50 × 0,13 / 4 = 1,6 N·m; W = 12 × 14² / 6 = 392 mm³; σ ≈ 4 MPa. Aceitável.

**Lista para a madeireira.**
- CH1: os cortes em 600 / 603 / 734 / 865 / 996 cabem em 1220 mm.
- SR1 (3000 mm): 836 + 836 + 536 + 536 + 128 com kerf cabem.
- SR2 é comprado só para 3 peças de 128 mm, o que é desperdício.
- S03 e S04 vão cortados a 536 mm exatos, contra a folha que manda cortar depois de montar.

## 4. Leitura de ofício
**Professor de STEAM.**
- As tarefas da criança são adequadas e têm conferência: lixar a borda do rasgo, medir os 128 mm, separar pela etiqueta, passar cola.
- A trilha tem seis temas na mensagem, mas o PDF tem 3 páginas. Não foi verificado em detalhe.

**Marceneiro.**
- Pontos certos:
  - sarrafos internos colados e parafusados pela face, sem parafuso no topo do compensado de 12 mm;
  - furo de início de 10 mm para o rasgo;
  - madeireira faz os cortes retos;
  - folga de 20 mm explícita.
- O que falta:
  - não diz qual parafuso comprar, nem o comprimento ou o pré-furo;
  - não dá a posição dos rodízios nem como fixá-los. O chat diz "não atravessar o fundo de 12 mm", e o caderno diz "sob os sarrafos";
  - não há lista de compras no caderno.

**Editor de manual.**
- As páginas 5 a 9 são um bloco de 36 contatos com o mesmo parágrafo repetido.
- "O que falta resolver" tem ~25 linhas, com 24 pares para "confirmar aquisição do adesivo".
- A união sarrafo × painel (face com face) aparece rotulada "Colagem direta de topo", com "Limites: contato estreito de borda".
- A p. 22 traz um esquema genérico em L, "Cola na borda da peça".
- As prévias e a capa não mostram rodas.

**Veredito.** Um iniciante entende a caixa, mas não sai do caderno sabendo o que comprar nem como fixar os rodízios.

## 5. Notas

| Critério | Nota | Evidência |
|---|---|---|
| A Caminho | 2 | Objeto de peças rígidas sobre rodízios: CAD e caderno, uso "empurrado", não ocupável. Proporcional ao pedido. |
| B Perguntas | 2 | Nove perguntas num bloco só, no primeiro turno: vão, saída, uso, conteúdo, ferramentas, material e corte, rodas, piso, orçamento. Nada foi repetido. O que a persona não sabia virou proposta rotulada. |
| C Conceito | 2 | A (caixa aberta), B (duas caixas) e C (com tampa) diferem de fato. A tabela traz volume, massa, peças, rodízios e forças nos 4 sentidos. Mostra também a consequência da C (passa do limite; parede cai para 113 mm). A ressalva de que rola antes de tombar foi dita. |
| D Contas | 2 | Cadeia 220 − 20 − 60 − 12 = 128, volume de 65 L, massa de 6,7 kg e 98 N conferem. As contradições numéricas do anexo (CM "34 mm do chão" contra Z 94; S03/S04 exatos contra "cortar na montagem") vêm do motor. O executor as identificou em `execucao.md`; a de S03/S04 foi corrigida na entrega. |
| E Segurança | 1 | Pontos cobertos: "não é assento nem carrinho", sem teste de carga com a criança, bordas lixadas, rasgo conferido para dedos, divisão adulto/criança. Falta o risco específico do uso: prender ou esfolar a mão entre a borda da caixa e o estrado (folga de 20 mm) ao empurrar a caixa para baixo da cama. Faltam também pé sob o rodízio e a fixação do rodízio. |
| F Ferramentas do plugin | 2 | Preflight, fluxo protegido, `review_construction` e exportação. As 4 falhas de contrato e a alocação de 9/13 peças foram relatadas e corrigidas (`execucao.md` 11–16). A limitação dos rodízios fora do CAD foi dita ao usuário. Conceito não vinculado (menor). |
| G Executável | 1 | Há lista de cortes para a madeireira, traçagem com o rasgo e 4 etapas com conferência. Mas não há lista de compras no caderno ("Compras e tempo" vazio, p. 2) e parafusos e rodízios não estão especificados. O ruído ocupa ~5 páginas. |
| H Honestidade | 2 | M2 declarado. A fonte do rodízio foi rotulada e mandada conferir. Preços e tempo aparecem como "não calculado". Prévias sem rodas e altura do CAD de 140 mm ditas. Duas ressalvas menores: a entrega não menciona o CM de 34 mm, embora `execucao.md` diga "Dito na entrega"; e o molde é chamado "do rasgo". |
| I Instruções | 1 | O orquestrador e a regra do sarrafo em chapa fina levaram à solução certa. O resto se descobriu por erro ou lendo código: o contrato de `review_construction` e de `book.records`; o veio dos sarrafos; o rodízio como `wheel` que o motor recusa. |

## 6. Falhas
- `[G] [maior] [executor]` **Caderno sem lista de compras.** A seção "Compras e tempo" (p. 2) só tem "Subtotal ... não calculado" e "Tempo ... não estimado". Faltam rodízios, parafusos, cola, grampos, lixa e acabamento. O `execution_plan.purchases` não foi preenchido. Em I01 e I02 foi. Contribui a falta de documentação do esquema (`atritos` I01-4).
- `[G] [maior] [instrução]` **Parafusos nunca especificados.** "parafuso ainda a especificar" aparece em ~24 uniões. A entrega diz "cabeça panela de 4 mm" sem comprimento nem pré-furo. `woodworking-joinery/SKILL.md` exige `model_hardware` para declarar parafuso, e não há caminho simples para "parafuso pela face no sarrafo" (atrito 12). Um iniciante não sabe o que comprar.
- `[G] [maior] [motor]` **Rodízios fora do CAD.** O `check_components` recusa componente abaixo das peças (atrito 1). Consequências:
  - prévias e capa sem rodas;
  - "Dimensões externas calculadas 900 × 600 × 140";
  - polígono de apoio no fundo inteiro;
  - nenhum sentido de rolagem marcado;
  - massa sem rodízios.

  A posição dos rodízios não aparece em lugar nenhum ("perto dos cantos, sob os sarrafos", Montagem 04). Isso contradiz `project-orchestrator/SKILL.md` §4 ("rodas ... entram em `components`"). Mesma família da falha de componente-carga do I01.
- `[E] [maior] [executor]` **Pinçamento entre a caixa e a cama não avaliado.** A caixa passa a 20 mm do estrado. Ao empurrá-la para dentro, a criança pode prender os dedos entre a borda superior e a travessa da cama. O anexo não lista esse cenário. `safety-assessment/SKILL.md` cita "pinçamento" entre os riscos com crianças.
- `[G] [maior] [motor]` **Ruído editorial excessivo.**
  - Itens 5 a 9 de "Como conectar as peças": 36 contatos com o mesmo parágrafo repetido, inclusive "contato livre: encostar sem cola".
  - "O que falta resolver" com ~25 linhas e 24 pares de "confirmar aquisição do adesivo". Contraria o limite de "máx. ~15 linhas" de `technical-drawing/SKILL.md` §1.1.
- `[G] [menor] [motor]` **União mal rotulada.** A união sarrafo × painel, face com face, sai como "Colagem direta de topo", com "Limites: Contato estreito de borda". A p. 22 tem um esquema genérico em L, "Cola na borda da peça". Contraria `technical-drawing/SKILL.md` §1.6 ("sem esquema genérico enganoso").
- `[D] [menor] [motor]` **Contradição interna do anexo.** Diz "centro de massa a 34 mm do chão", mas a tabela traz Z = 94 mm, e 94 é o valor real que recalculei. O `force_points` mede a altura a partir do apoio do modelo (o fundo), não do chão (atrito 9).
- `[D] [menor] [motor]` **S03/S04 com medida fixa.** A lista da madeireira corta os dois a 536 mm exatos, mas a folha de traçagem manda "cortar depois de montar" (p. 4). A reserva de 5 mm não chega ao `cut_settings`. Na entrega, o executor corrigiu pedindo à madeireira 10 mm a mais.
- `[G] [menor] [executor]` **Fixação dos rodízios contraditória.** O chat diz "parafusos que não atravessem o fundo de 12 mm, ou parafuso com porca-chapéu". O caderno diz "fixe os 4 rodízios embaixo, perto dos cantos, sob os sarrafos". Não há comprimento, posição nem número de parafusos para um rodízio de 40 kg.
- `[G] [menor] [motor]` **Molde da frente inteira.** O molde 1:1 da L01 sai em 6 A4 para um recorte de 130 × 32 mm. Bastaria a região (`template_regions`), ou cotar o retângulo com furos de canto.
- `[G] [menor] [executor]` **Segunda barra de sarrafo.** Uma barra de 3 m (SR2) é comprada só para 3 peças de 128 mm, e o executor não sugeriu retalho. A persona quer gastar pouco.
- `[E] [menor] [motor]` **Rasgo marcado como risco de cabeça.** O rasgo de 130 × 32 mm cai na "faixa de atenção 89–229 mm" por uma única dimensão (atrito 11). O motor não distingue rasgo estreito de vão de cabeça.
- `[F] [menor] [executor]` **Conceito não vinculado.** O caderno diz "Conceito: não vinculado nesta revisão" (p. 10). Contraria `product-concept-design/SKILL.md` l. 18–19.
- `[H] [menor] [executor]` **Autoavaliação imprecisa.** O `execucao.md` diz que o CM de 34 mm foi "Dito na entrega", mas a transcrição não fala disso. E a entrega chama `moldes/L01.pdf` de "molde do rasgo do puxador", quando é a frente inteira.
- `[I] [maior] [instrução]` **Contratos descobertos por erro:**
  - `review_construction` exige o material igual ao do catálogo ("compensado") e `reinforcements: []` na colagem simples;
  - `export_builder_documents` exige que `book.records` repita o `legacy_connection_report`.

  Foram 4 falhas antes do êxito (`execucao.md` 11–15; atritos 4–5). Nenhum SKILL.md descreve isso.
- `[I] [menor] [motor]` **Peças não alocadas sem falha.** Com `grain='a'`, os sarrafos de canto não couberam (9/13 alocados), e mesmo assim o status foi `completed_preliminary`. Deveria falhar ou avisar com destaque. Também não há orientação sobre o veio a ou b (atrito 6).

Contagem: bloqueante 0; maior 6; menor 10.

## 7. O que funcionou bem (não quebrar)
1. A cadeia de altura foi feita primeiro e mostrada ao usuário (220 − 20 − 60 − 12 = 128), com a condição "se o rodízio passar de 60 mm, a parede baixa".
2. Os três conceitos diferem de verdade e têm consequências numéricas. O executor descartou a tampa por altura e por risco de dedos.
3. Com `cut_by: supplier`, a "Lista de cortes para a madeireira" saiu coerente e bem ordenada. Esta parte do caminho funciona.
4. A regra da chapa fina foi aplicada: sarrafos internos, parafuso só pela face, furo de início de 10 mm no rasgo.
5. A limitação do motor (rodízios fora do CAD, prévias sem rodas, rolagem não marcada) foi dita ao usuário com franqueza.
