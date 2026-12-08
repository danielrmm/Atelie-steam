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

## Fase B — estabilidade e regras de marcenaria

### Estabilidade (`stability_data`, `review_technical`)
- `critical_forces`: força horizontal no ponto mais alto, na vertical do centro de massa, que leva o
  centro de pressão à borda do polígono de apoio, em +X, −X, +Y e −Y (N e kgf), mais `weakest_direction`.
  É indicador comparativo de corpo rígido, não capacidade nem limite seguro.
- `center_of_mass_height_mm` e `potential_energy_J` (m·g·h do centro de massa): consequência de queda.
- `friction={mu, basis}` (opcional, 0 < mu ≤ 1,5): cada caso com força horizontal informa `slides`; o
  bloco `sliding` diz, por sentido, se o objeto escorrega ou tomba primeiro. Sem atrito, o aviso
  `sliding_not_checked` permanece. Casos que escorregam viram bloqueio.
- Caso de referência sintético `examples/casa-boneca-sobrado-r003.json`: 62,8 N (−Y), 38,4 N (+Y),
  89,9 N (±X), centro de massa a 331 mm, 75,7 J — coerente com o cálculo manual da revisão (±5%).

### Componentes que não são madeira (`components`)
- Lista opcional no projeto: `{id, name, kind: ballast|foot|hardware|other, mass_kg, center_mm, box_mm,
  attached_to, basis, status}`. Validados contra IDs e envelope das peças; entram na massa e no centro de
  massa, aparecem como caixas cinza no `render_solid` (podem ser deslocados no explodido) e em
  `componentes.csv` no `export_project`. `modify_project` aceita `components` sozinho ou com `parts`.

### Uniões
- `planar_contacts` informa `contact_type` por peça (`face`, `edge`, `oblique`, `section`) e a normal.
- `review_connections`: parafuso ou cola em topo de chapa ≤ 15 mm gera alerta `face_edge_thin` com a
  alternativa de sarrafo; lista `thin_edge_alerts`.
- `propose_connection_methods`: em contatos de topo fino, `cleat` vem primeiro; saída `thin_edge_contacts`
  e `fit_on_assembly` (peças cujo topo encosta em faces de dois painéis opostos, com os pares e o eixo).
- Não implementado nesta rodada: predefinição de uniões que leve a M3 sem especificação manual. M3 exige
  sarrafos modelados (`model_connections`) e ferragens modeladas (`model_hardware`); a geração automática
  de sarrafos fica para a próxima rodada.
