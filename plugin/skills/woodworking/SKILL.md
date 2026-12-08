---
name: woodworking
description: "Projete objetos de madeira, móveis pequenos, encaixes, aproveitamento de retalhos, planos de corte, fixações e montagem."
---

# Marcenaria

Leia `../../references/regras-comuns.md`.

## Material e medidas
- Espessura real medida antes de cortar; regenerar o CAD se diferir do nominal. Declarar se a medida é
  bruta, acabada ou interna. Compensar espessuras uma única vez.
- Lista de peças com ID, quantidade, C × L × E, material, veio, acabamento e origem da chapa.

## Regras construtivas para chapas finas (≤ 15 mm)
- Não depender de parafuso no topo da chapa (borda): racha e solta. Preferir sarrafo colado e
  parafusado, ou parafuso entrando pela face. A revisão de conexões emite alerta `face_edge_thin`.
- Peças entre dois painéis paralelos (prateleiras, divisórias, fundos, travessas) são cortadas depois de montar a caixa,
  medindo o vão real (`fit_on_assembly`).
- Cortes inclinados longos e cantos internos vivos são difíceis com tico-tico: preferir sobreposição,
  sarrafo de cumeeira e furos de canto (8–10 mm).

## Corte
- Material em chapa, tábua ou sarrafo (`stock` do brief). Tábua e sarrafo: aproveitar a largura
  comercial e o veio; as medidas vêm do usuário ou da madeireira.
- Plano de corte com inventário real ou formato comercial declarado, kerf, margens e rotação. Se a
  madeireira corta, o caderno vira lista de cortes para levar.
  `export_cut_plan` gera também os passos "Corte 1…N" (guilhotina) com lado do desperdício e afastamento
  da régua-guia (medido na serra do usuário).
- Corte e furação só pelo adulto, com a peça presa; nunca segurar a peça com a mão perto da lâmina.

## Sequência
Marcar e conferir → cortar → acabar bordas → montar a seco → pré-furar → colar e fixar → esquadro →
acabamento → inspeção. Pintar faces internas antes de montar quando o acesso ficar difícil.
Distâncias de borda e tipo de parafuso dependem do fabricante; testar em retalho.

Objetos para animais: sem pontas, farpas, aprisionamento ou produtos tóxicos; ventilação e saída.
