# Atualização 0.9.4 — entrega construível para iniciante

Origem: revisão crítica do caso sintético "casa de boneca sobrado R003" (dez/2026). Objetivo: um caderno
que um adulto iniciante e uma criança consigam seguir do corte ao acabamento, sem prometer resistência.

## Fase A — instruções, ambiente e entrada de dados

### Instruções
- Os SKILL.md passam a descrever o estado atual, sem seções empilhadas por versão. O texto anterior está
  em `docs/historico/skills-0.9.3/` e o AGENTS.md anterior em `docs/historico/AGENTS-0.9.3.md`.
- Regras transversais em `plugin/references/regras-comuns.md`. O plugin é agnóstico de host.

### Ambiente
- `tools/setup_env.sh [venv]` cria o ambiente isolado e confere as importações. O pacote leva o script em
  `skills/parametric-cad/engine/tools/`. O preflight, quando falta um módulo, devolve o comando exato.

### Brief
- `normalize_tools(values)` converte nomes livres no vocabulário canônico (`TOOLS`): "serra tico-tico" →
  `serra`; "furadeira/parafusadeira" → `furadeira`, `parafusadeira`. Nomes desconhecidos não bloqueiam,
  mas aparecem em `optional_pending` e não contam para os métodos de união. `review_connections` e
  `review_construction` usam a lista normalizada.
- Campo `sheet` obrigatório para classes B e C:
  `{material, format_mm: [C, L], thickness_mm, thickness_status: measured|nominal_to_measure, source}`.
  Espessura nominal gera lembrete de medir antes de cortar.
- Catálogo: formatos de compensado 12 mm 2200 × 1600 (naval) e 2440 × 1220 (multilaminado), com fonte e
  disponibilidade não confirmada.

### Requisitos
- Origem `proposal`: valor proposto pelo agente. Pode ser ajustado sem evidência, mas aparece em
  `unconfirmed_proposals` até ser confirmado com `confirm_requirements(registry, expected_version,
  project_revision, {id: frase do usuário})`, que o promove a `user`. Rebaixar `user` é recusado.
- Vínculos a parâmetros do CAD: `/project/parts/<ID>/<origin|u|normal|thickness|blank|profile>[/i[/j]]`.
  São conferidos quando há projeto; `create_project`/`modify_project` conferem o resultado e bloqueiam
  (`blocked_requirement_conflict`) se a nova geometria contradiz um requisito.
