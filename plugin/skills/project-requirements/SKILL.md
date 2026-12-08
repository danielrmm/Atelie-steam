---
name: project-requirements
description: "Levante requisitos, dimensões, inventário de materiais, ferramentas, restrições e critérios de aceitação de projetos físicos."
---

# Requisitos e inventário

Leia `../../references/regras-comuns.md`. Pergunte só o que bloqueia a próxima etapa, mas pergunte cedo:
ferramentas e material mudam o projeto inteiro e não podem aparecer só no fim.

## Ficha mínima
1. Finalidade, usuários (idades), onde fica e como é usado; tamanho máximo.
2. Ferramentas que tem, vai comprar ou não tem. Para trabalho em madeira, percorrer o vocabulário
   canônico (`serra`, `furadeira`, `parafusadeira`, `grampos`, `esquadro`, `trena`, `régua-guia`,
   `bancada`, `lixadeira`, `lixa`, `EPI`); `normalize_tools` converte nomes livres ("serra tico-tico",
   "serra circular") e guarda o tipo de serra. Ferramentas fora do vocabulário (ferro de solda,
   multímetro, máquina de costura) são aceitas e ficam registradas.
3. Material disponível ou a comprar:
   - peças recortadas: campo `stock`, lista de itens `{kind: sheet|board|stick|other, material,
     size_mm, thickness_mm, thickness_status, source, cut_by: self|supplier|mixed}`. O catálogo
     (`search_material_catalog`) só tem chapas; medidas de tábua e sarrafo vêm do usuário ou da
     madeireira, com fonte. Espessura nominal fica "a medir". O campo antigo `sheet` continua válido;
   - outros projetos: lista de materiais e componentes do guia (`supplies`), com quantidade quando
     conhecida.
4. Quem corta ou executa (casa, madeireira, profissional), experiência, orçamento e prazo quando
   decidirem algo.

Classe A (mesa), B (chão/móvel) ou C (ocupável/escalável) vale para objetos modelados em CAD;
`validate_brief` não libera B/C sem `stock` ou `sheet` (`../parametric-cad/engine/docs/fluxo-0.9.1a.md`).

## Registro de requisitos
- `requirements.json` versionado, com origem `user`, `proposal`, `assumption` ou `reference`.
- Valor proposto pelo agente entra como `proposal`; só vira `user` com `confirm_requirements` e a frase
  do usuário como evidência.
- Mudança de requisito `user` exige `user_decisions`. Vínculos (`bindings`) podem apontar para valores
  do brief ou para parâmetros do projeto (`/project/...`).
- Classificar dados: confirmado, medido, referência, proposta, hipótese, calculado, pendente.
  Foto sem escala não dá medida. Inventário nominal não é estoque real.
