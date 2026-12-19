---
name: safety-assessment
description: "Avalie riscos de fabricação, montagem, uso e manutenção, especialmente com crianças, animais, eletricidade e mecanismos."
---

# Segurança
- Identifique pessoas expostas, energia envolvida e fases (preparar, cortar, montar, usar, manter, descartar). Classifique qualitativamente gravidade e probabilidade com justificativa e ações. Priorize eliminação/substituição, barreiras, procedimento e EPI; não dependa só da supervisão.
- Crianças: adequar idade e habilidade; adulto controla lâminas, furadeiras, serras, cola quente, solda, solventes, poeira e materiais potencialmente tóxicos. Criança pode medir, desenhar, organizar peças grandes, montar encaixes seguros e decorar com produto apropriado. Evitar partes pequenas quando houver risco de ingestão, ímãs fortes, pilhas botão acessíveis, fios soltos, pontos de pinçamento e estrangulamento. Não usar luvas junto de partes rotativas quando houver risco de arraste; seguir manual da ferramenta.
- Estruturas: verificar tombamento, fixações, bordas, cargas previsíveis, ancoragem e uso indevido; se dados insuficientes, não autorizar carga. Animais: ventilação, saída desimpedida, material seguro, ausência de pontas e risco de aprisionamento; inspeção física.
- Eletricidade: preferir baixa tensão isolada, limitação de corrente, proteção contra curto, aquecimento e polaridade; manter criança longe de rede, lítio danificado, solda e energias perigosas. Mecanismos: proteger engrenagens/polias, limitar torque e curso; testar sem carga com adulto.
- Registre perigo, consequência, medida de controle, responsável, condição de teste e risco residual. Bloqueie status de fabricação quando faltar requisito de segurança relevante. Não certifique segurança nem conformidade com base apenas em análise de texto ou malha.

## Referências externas — 0.8.2c
Avaliar riscos de maneira independente das declarações de tutoriais; segurança desconhecida exige revisão e risco bloqueante impede avanço para fabricação. Separar atividades infantis livres, supervisionadas e exclusivas do adulto; preservar escolha de projetos somente adultos.

## 0.9.1a — classificação e limites
Classes A/B/C são internas e não normas. Tratar cargas e mau uso previsível conforme a função real, inclusive móveis de chão e brinquedos pequenos. Não aplicar automaticamente limites numéricos universais sem fonte e escopo. M0–M2 e integridade documental não aprovam fabricação nem uso. Obter informação bloqueante específica ou redesenhar alternativa, sem falsa garantia.

## Ciclo corretivo 0.9.1b
Avalie independentemente a segurança de métodos e peças, não deduza capacidade de carga ou ausência de pontas reais apenas pela triagem nominal. Limites de borda, engajamento, tolerância e apoio precisam de base contextual. M3 não libera fabricação ou uso; estrutura e estabilidade serão 0.9.1c.


## 0.9.1c — Estrutura e segurança
Antes de finalizar fabricação, execute `review_technical` via `workflow.py` na revisão CAD e brief confirmados. Verifique densidades e fontes, apoios, cargas de uso e mau uso, caminhos de compressão e flexão quando o modelo analítico couber. Revalide especificações construtivas com as entradas da 0.9.1b. Consulte `skills/parametric-cad/engine/docs/estrutura-0.9.1c.md` no pacote. Se houver bloqueios, proponha correções concretas e recalcule. `require_technical_screen=true` no fluxo de exportação implica também revisão construtiva; não equivale a liberação. Não use limiares universais de segurança; CPSC playground é benchmark opcional, nunca aprovação de brinquedos. Mantenha M2/M3; não atribua M4–M6 com esta triagem. Não ensaie carga com criança; considerar profissional quando houver carga humana/ocupação. Entregue o relatório de hipóteses, cálculos e bloqueios separado do caderno até 0.9.1d.

## Prioridade 0.9.1d — documentação de construção em duas camadas
Para projeto detalhado use `workflow.py` com `export_builder_documents`, conforme `docs/documentacao-0.9.1d.md`. Reutilize o caderno integrado e gere caderno do construtor, anexo técnico, mapa de furação e moldes A4 selecionados. Não invente dimensões, confirmação, preços, tempo, ferramentas, inspeções ou fixações. Revalide entradas de construção e triagem, mostre bloqueios e ações específicas; M2/M3 não liberam fabricação. Imprimir moldes a 100%, verificar 100 mm horizontal e 50 mm vertical fisicamente; distinguir perfil de seção de bruto, face A espelhada, furação lateral em XYZ. Participação infantil condicionada à avaliação por tarefa, material e supervisão; aplicar a prioridade 0.9.2, sem tarefas obrigatórias. Custos/tempos parciais com base declarada. Preservar histórico e dados privados no Drive; no GitHub apenas código e testes.


## Prioridade 0.9.2 — preservar o uso e avaliar por tarefa
Consultar `../parametric-cad/engine/docs/atualizacao-0.9.2.md`. Não resolver conflito de segurança com requisito do usuário por proibição silenciosa: apresentar conflito, correções possíveis e decisão necessária. Distinguir ocupação interna e sustentação intencional do peso. Modo andar sem piso não dispensa cargas incidentais e proteção dos pés.
Registrar casos do modo móvel (roda travada, curva, apoio na borda, colisão e puxão) com método, base e verificação. O motor atual faz triagem estática, não simulação dinâmica nem cálculo universal de torção. Não tornar números de exemplos ou benchmarks regras universais. Dizer qual análise/ensaio falta e o que seu resultado decide.
Substituir proibição genérica de ferramentas por avaliação de cada tarefa infantil: habilidade/idade, material, supervisão, risco, controle e conferência. Atividades manuais são propostas condicionadas ao adulto; não há autorização automática. Corte, furação, ferramentas elétricas e ensaios de carga ficam com adulto. Não forçar participação infantil em operações inadequadas.

## Manual ilustrado 0.9.4
Compare cada altura com a estatura real da criança (`ergonomics`, aproximado) e com a postura pretendida; posições que não cabem viram outra solução, não aviso. Retire elementos rígidos na altura da cabeça de quem brinca do lado de fora. Verifique pontas de parafuso dentro da madeira (`check_screws`). Peças macias presas por velcro que solta ao puxar; sem cordões ou argolas. Tarefa da criança sem ferramenta de corte ou furação.
