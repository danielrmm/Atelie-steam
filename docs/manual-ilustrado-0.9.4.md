# Manual ilustrado de compra e montagem — 0.9.4

Módulo `adapters/illustrated_manual.py`. Gera, a partir da geometria CAD da revisão, um manual curto no estilo dos manuais LEGO para três momentos: comprar (lojas e madeireira), cortar (ordem numerada dos cortes) e montar com uma criança. Complementa `export_builder_documents` (0.9.1d); não o substitui. Status fixo: preliminar, não libera fabricação nem uso.

## Operações (CLI `project_cli.dispatch`)
| operação | entrada | saída |
|---|---|---|
| `review_illustrated_manual` | project, spec | problemas (bloqueiam) e avisos |
| `export_illustrated_manual` | project, spec, allow_exposed_screws=false | pasta `{id}-R{rev}-manual-ilustrado` com páginas PNG, PDF, manifesto, âncoras, miniaturas e vistas; nunca sobrescreve |
| `export_scene` | project, scene, name | PNG da cena em escala (cores, decalques, bonecos, corte, cotas) |
| `estimate_paint` | project, finishes, coverage_m2_per_l, coats, waste, cans_ml | área, ml e lata sugerida por cor |
| `cut_sequence` | cut_plan (de `plan_cut`) | cortes numerados por chapa |
| `ergonomics` | stature_mm | alturas aproximadas (não normativas) em pé, sentada, ajoelhada |

Funções auxiliares Python: `render_step_view`, `render_scene`, `check_screws`, `expand_screws`, `thumbnails`, `draw_cut_sheet`.

## spec
- `title`, `origins {id: 'chapa A' | 'sarrafo 2'}`, `sizes {id: '620 × 340'}`, `names {id: nome curto}`, `colors {id: '#RRGGBB'}`.
- `pages_before` / `pages_after`: páginas livres `{group, title, images[{path, cap}], facts[[rótulo, valor]], stores[{store, items[[qtd, descrição, preço]]}], items, kid, check}`.
- `steps`: `{section: [n, título, subtítulo]}` ou passo `{title, group, add[ids], views[], items[[n|'', texto]], kid, check, tools, wait, wait_before, legend, figures}`.
- Vista: `move {id: [dx,dy,dz]}` (encaixar), `arrows`, `glue`/`tape` (faixas `box` ou `panel`), `screws` (explícitos ou `line`), `marks [[n, xyz]]`, `dims [[a, b, texto]]`, `labels`, `xray`, `ghost`, `subassembly`, `camera`, `zoom`, `focal`, `caption`, `front`, `extras`.

## Verificações
1. Cada peça do projeto entra exatamente uma vez; título, itens, tarefa da criança e conferência obrigatórios.
2. Números dos itens = números marcados na imagem do mesmo passo.
3. Parafusos: cabeça na superfície e ponta dentro da madeira (`check_screws`, sólidos cadquery). Ponta exposta bloqueia a exportação.
4. Totais de parafusos por tipo vêm das vistas, não do texto.

## Exemplo
`python examples/mini_trailer/manual_demo.py SAIDA` — mini trailer fictício de 25 peças (compensado 10 mm e sarrafos 25 × 50): 16 páginas, 11 passos, 123 parafusos verificados. Inclui cena com boneco de 1,20 m, corte transversal, folha da madeireira gerada de `plan_cut` e estimativa de tinta.

## Limites
- Sem cálculo de resistência das uniões; parafuso dentro da madeira não é parafuso suficiente.
- Proporções do boneco são aproximadas (`normative: false`); o teste de alturas com a criança real decide.
- Rendimento de tinta é declarado pelo usuário/fabricante; a estimativa só multiplica área.
- A ordem dos cortes segue a heurística guilhotinada de `plan_cut`; confirmar com o operador da seccionadora.
- Layout testado em 1080 px de largura (leitura no celular) e PDF A4 por página; avaliação humana do manual impresso ainda pendente.
