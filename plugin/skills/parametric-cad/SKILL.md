---
name: parametric-cad
description: "Modele peças e conjuntos paramétricos, gere código OpenSCAD, modelos geométricos e arquivos de intercâmbio quando houver motor disponível."
---

# CAD paramétrico

Leia `../../references/regras-comuns.md`. O motor fica em `engine/` (no checkout, na raiz do
repositório). Documentação: `engine/docs/`.

## Executar
1. `python scripts/atelie.py --locate` e `preflight` (modo `cad` ou `book`). Sem dependências:
   `bash engine/tools/setup_env.sh` cria um venv com `requirements-observed.txt` e
   `requirements-visual.txt` e imprime o Python a usar. Repetir o preflight.
2. Projeto detalhado sempre pelo fluxo protegido: `run_workflow` com brief validado e
   `requirements` (`engine/docs/fluxo-0.9.1a.md`, `atualizacao-0.9.2.md`). Operações de baixo nível
   (`project_cli.py`) ficam para exploração, render e testes.
3. Conferir `workflow-report.json` (`completed_preliminary`), hash e saídas. Falha → dizer a causa;
   modo degradado rotulado na capa e na resposta.

## Modelar
- mm, origem, eixos e IDs persistentes; uma fonte única (JSON do projeto) para geometria, BOM,
  desenhos e cortes. Painéis livres: woodworking-freeform. Juntas usinadas: woodworking-joinery.
- Componentes que não são madeira (rodas, pés, ferragens, lastro, motor, bateria) em `components`
  com massa, posição e caixa.
- STEP reimportado e comparado (contagem, volume, limites); STL é malha; DXF de contorno não é CNC.

## Operações principais
`create_project`, `modify_project`, `render_solid`, `export_project`, `export_cut_plan` (com passos de
corte), `propose_connection_methods`, `review_construction`, `review_technical` (forças críticas ±X/±Y no
ponto de aplicação de `force_points`, rodas e sentido de rolagem, energia potencial e, com `friction`,
escorregamento), `run_corrective_plan`,
`export_builder_documents`, `export_project_package`, `prepare_step_view`.

Scripts de famílias antigas (caixa, biblioteca 0.4, oficina 0.3) continuam em `scripts/` com seus
README; não extrapolar seu escopo.
