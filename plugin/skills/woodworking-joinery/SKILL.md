---
name: woodworking-joinery
description: "Selecione, modele e revise juntas e encaixes de marcenaria, cavilhas e interfaces de fixação, considerando material, ferramentas, geometria, desmontagem e segurança."
---
# Tecnologia construtiva de marcenaria
Leia `../../references/juntas-0.6.md` para aplicações, restrições e roteiro de seleção. Não escolher pela complexidade visual; começar pela função e pela viabilidade com ferramentas existentes. Identificar dimensões de bruto, medidas reais, material, veio, umidade, solicitação, acesso e acabamento. Comparar duas soluções quando houver escolha relevante; identificar motivo de exclusão e dados bloqueantes. Não alegar resistência sem cálculo ou ensaio.

Para juntas retangulares e amostras, `../parametric-cad/scripts/marcenaria.py` implementa topo, rasgo, rebaixo, meia-madeira, cavilhas, espiga passante, dentado, andorinha deslizante e meia-esquadria, mais envelope de parafuso. Exporte STEP e reimporte; valide interferências e volume, e verifique montagem possível. O envelope de parafuso não é furo piloto nem peça de catálogo. Andorinha deslizante não é junta de canto. As folgas e proporções são exemplos, não recomendações de fabricação. Não declarar teste de resistência, trajetória ou processo executado se ausente.

Produza ficha por solução: função, material, ferramentas, peças, geometria, tolerância nominal versus de processo, risco, sequência a seco, inspeção, critérios de aceitação e limitações. Se útil, oferecer corte esquemático interativo diretamente na conversa, sem confundi-lo com geometria CAD validada. Sempre oferecer PNG estático e arquivo técnico quando gerados. Usar `../parametric-cad/scripts/detalhes_caixa.py` para perfis 1:1 em mm do piloto; não equivale a código CNC. Para dados reais, revise medida, ferragem de fabricante, raios de usinagem, sequência de montagem, resistência, estabilidade, adesivo e segurança.

## Referências externas — 0.8.2c
Consultar reference-library quando seleção de junta for incerta; distinguir experimento de autor de especificação validada. Usar manuais de fabricantes e fontes técnicas, validar em retalho e não generalizar capacidade.

## Manual construtivo 0.8.3
Defina técnicas e interfaces explícitas no relatório de conexões; o manual deve explicar as uniões no momento em que as peças e reforços aparecem. Incluir furo de passagem, pré-furo e profundidade a partir do registro nominal, ferramenta e ensaio. Não presumir grampos, adesivos, ferragens comerciais ou resistência; colagem proposta requer confirmação.

## Ciclo corretivo 0.9.1b
Especifique função, técnica, adesivo, preparação, prensagem/cura, fixador e furações; use review_construction, model_hardware e a seleção dimensional. Cada face de sarrafo exige decisão física. Não adote mínimos universais de borda/engajamento. Ferragens nominais e contato livre ainda demandam verificações específicas. Explique etapas a iniciantes.


## 0.9.1c — Estrutura e segurança
Antes de finalizar fabricação, execute `review_technical` via `workflow.py` na revisão CAD e brief confirmados. Verifique densidades e fontes, apoios, cargas de uso e mau uso, caminhos de compressão e flexão quando o modelo analítico couber. Revalide especificações construtivas com as entradas da 0.9.1b. Consulte `../parametric-cad/engine/docs/estrutura-0.9.1c.md`. Se houver bloqueios, proponha correções concretas e recalcule. `require_technical_screen=true` no fluxo de exportação implica também revisão construtiva; não equivale a liberação. Não use limiares universais de segurança; CPSC playground é benchmark opcional, nunca aprovação de brinquedos. Mantenha M2/M3; não atribua M4–M6 com esta triagem. Não ensaie carga com criança; considerar profissional quando houver carga humana/ocupação. Entregue o relatório de hipóteses, cálculos e bloqueios separado do caderno até 0.9.1d.

## Prioridade 0.9.1d — documentação de construção em duas camadas
Para projeto detalhado use `workflow.py` com `export_builder_documents`, conforme `../parametric-cad/engine/docs/documentacao-0.9.1d.md`. Reutilize o caderno integrado e gere caderno do construtor, anexo técnico, mapa de furação e moldes A4 selecionados. Não invente dimensões, confirmação, preços, tempo, ferramentas, inspeções ou fixações. Revalide entradas de construção e triagem, mostre bloqueios e ações específicas; M2/M3 não liberam fabricação. Imprimir moldes a 100%, verificar 100 mm horizontal e 50 mm vertical fisicamente; distinguir perfil de seção de bruto, face A espelhada, furação lateral em XYZ. Criança somente em atividades seguras sem ferramentas, com adulto; sem tarefas obrigatórias. Custos/tempos parciais com base declarada. Preservar histórico e dados privados no Drive; no GitHub apenas código e testes.
