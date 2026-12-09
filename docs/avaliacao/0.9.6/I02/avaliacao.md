# Avaliação — I02 (banquinho para a pia)

Avaliador independente, ficha 0.9.6. Fontes:
- `cartao.json`, `transcricao.md`, `execucao.md` e `atritos.md`;
- `saidas/BANQUINHO-I02-R002-construtor/*.pdf`: texto extraído; caderno de 22 p. e molde L01 renderizados a 50 dpi e olhados;
- `saidas/projeto-r002.json` e `trabalho/technical-r002.json`;
- os SKILL.md do pacote.

## 1. Cartão × transcrição
As respostas da persona vêm do cartão: 6 anos, 22 kg, subir 25–30 cm, pia a 85 cm, piso cerâmico às vezes molhado, sem material ("compraria o que você indicar"), ferramentas e orçamento da base. O espaço diante da pia não está no cartão; a persona respondeu "não sei, o que você sugere?". O executor deixou isso como pendência e não inventou o valor. "Ela vai subir e ficar em pé" decorre do pedido. As escolhas seguiram as recomendações. **Ok.**

## 2. Os arquivos existem?
Sim. Estão em `saidas/`:
- caderno (22 p.), anexo (6 p.), trilha (3 p.) e mapa (1 p.);
- 9 moldes e `banquinho-R002.step`;
- ZIP em `retomada/`;
- duas prévias PNG.

A lista para a madeireira **não** está em nenhum PDF. Só aparece na mensagem final.

## 3. Contas refeitas
- **Cadeia de alturas.**
  - Sapata 18 + lateral 244 + degrau 18 = 280 mm.
  - Degrau de baixo: patamar a 104 + 18 + sapata 18 = 140 mm.
  - Espelho S02: 262 − 140 = 122 mm.
  - Travessas: 400 − 2 × 18 = 364 mm.
  - Recorte da lateral: 180 × 140, e 180 + 220 = 400 de profundidade.
  - **Fecha.** A `projeto-r002.json` confirma as origens: T01 z = 262, T02 z = 122, P01 x = −40, P02 x = 340.
- **Massa.** Área das peças = 495 448 mm² × 18 = 8,92 dm³ × 600 = 5,35 kg. **Confere** (5,37 kg com os pés).
- **Tombamento do banquinho vazio, no degrau de cima (280 mm).**
  - ±X: 52,7 N × 0,240 / 0,28 = 45,1 N.
  - −Y: 52,7 × 0,214 / 0,28 = 40,2 N.
  - **Confere.**
- **Flexão de T01** (vão de 400 mm, b = 220, h = 18, P = 2 × 22 kg = 432 N no centro).
  - M = PL/4 = 43,2 N·m.
  - W = 220 × 18² / 6 = 11 880 mm³.
  - σ = 3,6 MPa. **Confere** (3,67).
  - A flecha de 1,09 mm implica E ≈ 5 GPa (hipótese do executor, aceitável).
  - Adulto de 80 kg: σ ≈ 6,7 MPa, ainda baixo para compensado. As ligações, porém, não foram verificadas.
- **Mau uso lateral, como o motor calculou.**
  - Peso total: (5,37 + 22) × 9,81 = 268,5 N.
  - CM do conjunto: x = (5,37 × 200 + 22 × 30) / 27,37 = 63,4 mm, ou seja, 103,4 mm da borda da sapata (x = −40).
  - Deslocamento com 50 N a 280 mm: 50 × 0,28 / 268,5 = 52 mm.
  - Margem 51 mm. **Reproduz o motor.**
- **O mesmo caso com a força onde ela realmente entra.** A criança que se apoia na pia empurra com as mãos na borda da pia, a cerca de 850 mm do chão, não na superfície do degrau.
  - Deslocamento: 50 × 0,85 / 268,5 = 158 mm.
  - Margem lateral: 103 − 158 = **−55 mm (tomba)**.
  - Caso TRÁS: 92,6 − 158 = **−65 mm**.
  - O `technical-r002.json` confirma que as forças de 50 N estão em `point_mm` com z = 280 (superfície do degrau). As margens "40 mm ou mais" ditas ao usuário (transcrição, turno 5) são otimistas por um fator de cerca de 3 no momento.
- **Polígono de apoio.**
  - O motor usa as sapatas inteiras (`supports: [P01, P02]`).
  - Os 4 pés de borracha (60 × 40 mm, `center_mm` x = 10/390, y = 30/410) levantam as sapatas 3 mm e passam a ser o apoio real: X −20 a 420 e Y 10 a 430.
  - Mesmo com as forças na altura do motor, as margens caem cerca de 20 mm de lado e 10 mm na frente e atrás (lateral 51 → ~31 mm).
- **Escorregamento vazio.** 0,3 × 52,7 = 15,8 N. **Confere.**
- **Plano de corte.** Os brutos e o kerf de 3 mm cabem na chapa 2200 × 1600 (rendimento de 15,5%). A sugestão de pedir meia chapa ou retalho foi do executor. **Ok.**

## 4. Leitura de ofício
- **Professor de STEAM.**
  - A tarefa de medir o patamar de 104 mm é real e foi corrigida na revisão.
  - Lixar, passar cola com pincel e separar os pés são tarefas adequadas.
  - A tarefa de separar os pés de borracha tem risco de engolir, mas o controle está escrito.
- **Marceneiro.**
  - **Pontos fortes:** a estrutura é sensata, porque os degraus apoiam no topo das laterais e trabalham à compressão. O compensado naval de 18 mm também foi bem escolhido. O mesmo vale para as sapatas, que não avançam na frente.
  - **Falhas:**
    - o recorte em L das laterais tem canto interno e não traz furo de alívio;
    - a montagem 02 parafusa os degraus em duas laterais soltas, sem travessas, sem grampo e sem ajudante;
    - o pré-furo não tem diâmetro.
- **Editor de manual.**
  - O caderno contradiz a decisão combinada: traz 14 cortes com tico-tico e régua-guia na chapa inteira, quando o combinado foi que a madeireira corta os retângulos.
  - "Confirmar: grampos, serra" se repete em todas as peças.
  - As páginas 11 e 14 estão quase vazias, e o esquema genérico em L aparece duas vezes (p. 19 e 21).
  - O molde da lateral sai em 6 folhas A4 com só retas.
- **Conclusão.** Um iniciante consegue construir, mas precisa da mensagem do chat para saber o que levar à madeireira. A segurança contra tombamento depende de margens calculadas com a força na altura errada.

## 5. Notas

| Critério | Nota | Evidência |
|---|---|---|
| A Caminho | 2 | Classe C (ocupável) identificada no turno 2. CAD de peças e caderno, triagem com casos de uso e mau uso. |
| B Perguntas | 2 | Sete perguntas em bloco no turno 1: peso, altura, piso, espaço, ferramentas, material e criança. A segunda rodada só confirmou as propostas. O espaço não medido virou pendência "antes de comprar". |
| C Conceito | 2 | A (um degrau) × B (dois degraus) com massa, forças nos 4 sentidos, CM, casos com criança e subida. A A tomba no mau uso; a B foi recomendada com o custo dito (mais chão, mais 2 peças). Depois vieram 3 opções corretivas com tamanho e margens. |
| D Contas | 1 | Alturas, massa, forças vazias e flexão conferem. Mas os casos de mau uso põem a força das mãos na superfície do degrau (z = 280), não a ~850 mm: o caso lateral passa de +51 para −55 mm. O polígono usa as sapatas, não os pés de borracha. |
| E Segurança | 1 | Bons controles: pés antiderrapantes, teste no piso molhado, descer de frente, supervisão nos primeiros usos, quinas, cura e ensaio do adulto sem a criança. O risco de tombar para o lado ou para trás ao se apoiar na pia fica subestimado. O ensaio do adulto não tem carga nem procedimento definidos. Não há encaminhamento nem limite de quem pode subir além da criança. |
| F Ferramentas do plugin | 2 | Fluxo protegido e revisão R001 → R002 com triagem refeita. As falhas `native_failed` e `blocked_requirement_conflict` foram relatadas e corrigidas (`execucao.md` 5–6). A inspeção pegou a medida de 122 mm vinda do R001. O executor não usou `run_corrective_plan`, mas disse isso (atrito 6). O conceito não foi vinculado. |
| G Executável | 1 | As medidas, as compras (com 4 × 40 e a quantidade) e as 4 etapas com conferência existem. Mas o caderno manda cortar a chapa inteira em casa com régua-guia, contra a decisão tomada. A lista da madeireira só está no chat. Faltam pré-furo, furo de canto e ordem de montagem estável. Há ruído repetido. |
| H Honestidade | 2 | As forças de 50 N são "hipóteses de triagem minhas e não vêm de norma". Os preços aparecem como não consultados. Formato de chapa a confirmar. M2, "a palavra final é do seu teste físico". |
| I Instruções | 1 | O orquestrador e a skill de segurança levaram aos casos de mau uso e ao ciclo corretivo. Faltou orientar a altura de aplicação da força para ocupantes e a ordem de grandeza das forças. `cut_by: mixed` não tem efeito descrito. O enum de status e o problema de int/float só aparecem por erro. |

## 6. Falhas
- `[D] [maior] [instrução]` A força horizontal de mau uso está aplicada na superfície do degrau, e não onde a criança empurra (mãos na borda da pia, ~850 mm). Com a força na altura da pia, o caso lateral fica em −55 mm e o de trás em −65 mm; o motor mostra +51 e +40. Evidência: `technical-r002.json`, `MAU-USO-LADO` `point_mm [30, 290, 280]`; conta na seção 3. A causa está em dois lugares:
  - `safety-assessment/SKILL.md` diz "usar as forças ... no ponto onde a força entra (puxador, assento, tampo, alça)" e não fala da força transmitida pelo corpo de quem está em cima;
  - o motor só aceita força em ponto da peça (igual ao atrito 6 do I01).

  É falha comum a I01 e I02.
- `[E] [maior] [executor]` A segurança apresentada ao usuário se apoia nessas margens: "Ela passa todos os casos que simulei com folga de 40 mm ou mais" (turno 5). O executor não questionou a altura da força nem pediu uma ação de controle, como encostar o banquinho no gabinete ou não se pendurar na pia. Para objeto ocupável por criança, o caso lateral precisava de mais base ou de aviso explícito.
- `[D] [menor] [motor]` O polígono de apoio usa a face inteira das sapatas (`supports: ["P01","P02"]`), mas o objeto apoia nos 4 pés de borracha de 3 mm, recuados 20 mm de lado e 10 mm na frente e atrás (componentes PE1–PE4 em `projeto-r002.json`). As margens ficam 10–20 mm otimistas.
- `[G] [maior] [motor]` Com `cut_by: mixed`, o caderno gera "Corte 1…14" com tico-tico e "Prenda a régua-guia" na chapa de 2200 × 1600 (caderno p. 3–4). Isso contradiz a decisão registrada (madeireira corta os retângulos), e a lista para a madeireira fica só no chat. `project-requirements/SKILL.md` oferece `mixed` sem dizer o efeito; `builder_layout` só trata `supplier` (atrito 1, conferido no texto).
- `[G] [maior] [motor]` Ruído e contradição nas pendências e etapas:
  - "Especificar parafuso e pré-furo (15 itens)" e "Limites: Não especifica diâmetro, comprimento", ao lado de "parafusos 4 × 40 mm ... 2 a 3 por união";
  - "Caminho de compressão não demonstrado para S01, S02, S03" e "Carga humana: ... ensaio indispensável" como linhas genéricas em "Antes de cortar" (p. 2);
  - esquema genérico em L nas p. 19 e 21, contra `technical-drawing/SKILL.md` §1.6;
  - páginas 11 e 14 quase vazias.
- `[G] [menor] [instrução]` "Confirmar: grampos, serra" repetido em todas as 9 peças (p. 13–14) e em cada etapa, porque grampos "a comprar" não entram em `tools`. `project-requirements/SKILL.md` §2 cita "vai comprar", mas não diz onde registrar (atrito 9).
- `[G] [maior] [executor]` O diâmetro do pré-furo nunca é dado. A Montagem 02 diz "com pré-furo, a 9 mm da borda", mas não o diâmetro na face nem no topo de 18 mm. Parafuso de 4 mm no topo de compensado sem pré-furo correto pode rachar.
- `[G] [menor] [executor]` O recorte em L das laterais (180 × 140, canto interno) não traz furo de canto. `woodworking/SKILL.md` recomenda "furos de canto (8–10 mm)"; a Montagem 01 diz só "recorte o canto com a tico-tico".
- `[G] [menor] [executor]` Ordem de montagem instável: a Montagem 02 parafusa os degraus "com as laterais em pé" antes das travessas, sem grampo, gabarito ou ajudante. O usuário não tem bancada.
- `[E] [menor] [executor]` O ensaio do adulto ("sobe no degrau de cima segurando num apoio") não define carga, duração nem critério. O caso MAU-USO-ADULTO só verifica estabilidade, não as ligações.
- `[G] [menor] [motor]` Moldes 1:1 para peças só de retas. A L01 sai em mosaico de 6 A4 quase vazias (`moldes/L01.pdf`), contra "Retas vão cotadas" (`technical-drawing/SKILL.md`).
- `[F] [menor] [executor]` O conceito não foi vinculado: o caderno, p. 6, diz "Conceito: não vinculado nesta revisão". Contraria `product-concept-design/SKILL.md`, linhas 18–19.
- `[I] [menor] [instrução]` O contrato do motor só se descobre por erro:
  - o `status` de `components` não aceita `pending` (enum não documentado);
  - um vínculo com int 262 não casa com float 262.0, e a mensagem cita o "brief".

  Ver `execucao.md` 5–6 e atritos 2–3.
- `[I] [menor] [instrução]` Não há ordem de grandeza para forças de mau uso em objeto de subir (atrito 5). O resultado depende de escolhas livres do executor (50 N, 30 mm da borda).

Contagem: bloqueante 0; maior 5; menor 9.

## 7. O que funcionou bem (não quebrar)
1. A triagem do R001 achou o tombamento no mau uso e levou a 3 alternativas corretivas com tamanho, margens e consequências. A escolha foi registrada como revisão R002 com histórico.
2. A estrutura é correta para carga humana: degraus sobre o topo das laterais, laterais sobre as sapatas, caminho de compressão demonstrado e flexão conferida (3,6 MPa).
3. O pedido foi tratado como classe C, com piso molhado e criança, desde o turno 2, e o material foi escolhido pela umidade (naval × MDF).
4. A inspeção das páginas pegou a medida de 122 mm herdada do R001 na tarefa da criança.
5. A honestidade foi consistente: hipóteses próprias rotuladas, sem preços, M2 e "não liberado para uso".
