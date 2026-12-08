---
name: project-orchestrator
description: "Coordene projetos de marcenaria, engenharia DIY, mecanismos, maquetes, fabricação digital e STEAM, inclusive quando uma ideia ainda não tem dimensões."
---

# Orquestração de projetos

Leia `../../references/regras-comuns.md` antes da primeira entrega técnica da sessão.

## 1. Classificar o pedido
Ideia/conceito, projeto preliminar, fabricação ou revisão. Pergunta simples recebe resposta simples;
não imponha o fluxo inteiro.

## 2. Levantar dados (skill project-requirements)
Antes de qualquer CAD de classe B ou C, obter de uma vez, aproveitando o que já foi dito:
- finalidade, escala e usuários (idade das crianças);
- classe A (mesa), B (chão/móvel) ou C (ocupável/escalável), apoio e fixação possível;
- envelope externo XYZ máximo;
- ferramentas pelo vocabulário canônico do brief (serra, furadeira, parafusadeira, grampos, esquadro,
  trena, régua-guia, bancada, lixadeira, lixa, EPI), perguntando item a item o que tem ou vai comprar;
- material, formato comercial da chapa (itens `kind: sheet` do catálogo, com fonte) e espessura medida
  ou "nominal, a medir" (campo `sheet` do brief);
- quem corta (casa ou madeireira) e experiência.

## 3. Conceito (product-concept-design, reference-library quando útil)
Duas ou três alternativas que diferem de fato, com consequências numéricas. Para objetos de chão,
estimar a força crítica de tombamento nos quatro sentidos (`critical_forces` da triagem) antes de pedir
a escolha. Registrar a escolha do usuário; propostas do agente ficam com origem `proposal`.

## 4. Modelagem detalhada (parametric-cad)
`atelie.py --locate` → `preflight` → `validate_brief` → `new_requirements` → `run_workflow`
(`create_project` / `modify_project`, com `requirements` e `require_requirements=true`).
Doc: `../parametric-cad/engine/docs/fluxo-0.9.1a.md` e `atualizacao-0.9.2.md`.

## 5. Revisões de engenharia
- Uniões: `propose_connection_methods` → decisões → `review_construction` (woodworking-joinery).
  Atender aos alertas de face × topo (parafuso no topo de chapa fina → sarrafo).
- Estrutura e estabilidade: `review_technical` (safety-assessment). Usar componentes extras (lastro,
  pés) no projeto, não forças avulsas.
- Bloqueio → alteração CAD explícita e `run_corrective_plan` (até 3 ciclos, mesma base de cálculo);
  se não fechar, 2–3 alternativas ao usuário.

## 6. Documentos (technical-drawing)
`export_builder_documents` gera caderno do construtor (pendências por momento, passos de corte, folhas de
traçagem), anexo técnico, moldes, gabaritos de ângulo e, com `family=true`, a trilha da criança. Pergunte
ao usuário a distância lâmina–borda da sapata da serra para preencher `guide_offset_mm`. Submeter a design-review e inspecionar
as páginas renderizadas antes de entregar.

## 7. Entregar
PNG na conversa, PDFs e STEP separados, pacote de retomada. Dizer a maturidade (M2/M3 = estudo) e as
pendências que impedem comprar, cortar e usar.
