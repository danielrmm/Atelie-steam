---
name: project-requirements
description: "Levante requisitos, dimensões, inventário de materiais, ferramentas, restrições e critérios de aceitação de projetos físicos."
---

# Requisitos e inventário

Leia `../../references/regras-comuns.md`. Pergunte só o que bloqueia a próxima etapa, mas pergunte cedo:
ferramentas, chapa e espessura mudam o projeto inteiro e não podem aparecer só no caderno.

## Ficha mínima antes do CAD (classes B e C)
1. Finalidade, escala e usuários; classe A/B/C; apoio, fixação possível e envelope externo XYZ.
2. Ferramentas: percorrer o vocabulário canônico item a item (tem, vai comprar, não tem) e registrar em
   `tools` o que estará disponível. Nomes livres ("serra tico-tico") são normalizados para o vocabulário canônico
   (`serra`, `furadeira`, `parafusadeira`, `grampos`, `esquadro`, `trena`, `régua-guia`, `bancada`,
   `lixadeira`, `EPI`) por `normalize_tools`.
3. Campo `sheet`: material, formato comercial (`search_material_catalog(kind='sheet')`, com fonte),
   espessura e `thickness_status` (`measured` ou `nominal_to_measure`, a medir antes de cortar).
4. Quem corta (casa ou madeireira), experiência, orçamento e prazo quando decidirem algo.

`validate_brief` não libera CAD de classe B/C sem o campo `sheet` (ver
`../parametric-cad/engine/docs/fluxo-0.9.1a.md`).

## Registro de requisitos
- `requirements.json` versionado, com origem `user`, `proposal`, `assumption` ou `reference`.
- Valor proposto pelo agente (ex.: pé-direito, recuo da base) entra como `proposal`; só vira `user`
  com `confirm_requirements` e a frase do usuário como evidência.
- Mudança de requisito `user` exige `user_decisions`. Vínculos (`bindings`) podem apontar para valores
  do brief ou para parâmetros do projeto (`/project/...`).
- Classificar dados: confirmado, medido, referência, proposta, hipótese, calculado, pendente.
  Foto sem escala não dá medida. Inventário nominal não é estoque real.
