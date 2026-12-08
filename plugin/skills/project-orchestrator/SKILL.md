---
name: project-orchestrator
description: "Leve uma ideia de projeto físico até a execução: marcenaria, circuitos, casa, oficina, artesanato, brinquedos, maquetes e STEAM, com ou sem dimensões definidas."
---

# Da ideia à execução

Leia `../../references/regras-comuns.md` antes da primeira entrega técnica da sessão.
O usuário cita uma ideia e o projeto é construído junto, em etapas. Pergunta simples recebe resposta
simples; não imponha o fluxo inteiro.

## 1. Entender a ideia e escolher o caminho
Identifique o tipo de trabalho e use só o que serve:
- **Peças rígidas recortadas** (chapa, tábua, sarrafo): móvel, brinquedo, caixa, suporte, estante,
  carrinho → CAD de peças e caderno do construtor (passos 4–6).
- **Sem geometria de peças a modelar** (circuito, costura, papelão, horta, reparo, receita de oficina)
  → guia passo a passo (`export_step_guide`, passo 6b), sem CAD.
- **Misto** (estrutura de madeira com circuito, por exemplo) → CAD para a estrutura e guia para o resto.
- Mecanismos: mechanical-design. Referências e inspiração: reference-library.

## 2. Levantar dados (project-requirements)
Perguntar cedo e de uma vez o que bloqueia a próxima etapa, aproveitando o que já foi dito: finalidade,
usuários (idade das crianças), onde fica e como é usado, tamanho máximo, ferramentas que tem ou vai
comprar, materiais disponíveis e quem corta. Para CAD de objetos de chão ou ocupáveis (classe B/C),
`validate_brief` exige `stock` (chapa, tábua, sarrafo ou outro) ou o antigo `sheet`.

## 3. Conceito (product-concept-design, engineering-design)
Duas ou três alternativas que diferem de fato, com consequências: número de peças, cortes, massa,
custo relativo, dificuldade com as ferramentas declaradas e, para objetos de chão, força crítica de
tombamento nos quatro sentidos. Propostas do agente ficam com origem `proposal` até o usuário escolher.

## 4. Modelagem detalhada (parametric-cad)
`atelie.py --locate` → `preflight` → `validate_brief` → `new_requirements` → `run_workflow`
(`create_project` / `modify_project`, com `requirements` e `require_requirements=true`).
Peças compradas (rodas, pés, ferragens, lastro, motor, bateria) entram em `components` com massa.

## 5. Revisões
- Uniões: `propose_connection_methods` → decisões → `review_construction` (woodworking-joinery).
- Estrutura e estabilidade: `review_technical` (safety-assessment). Informar `force_points` onde a força
  realmente entra (puxador, assento, tampo, alça); padrão é o topo. Rodas são detectadas (componentes
  `wheel` ou peças redondas apoiadas no chão) e o sentido em que o objeto rola é marcado.
- Bloqueio → alteração CAD explícita e `run_corrective_plan` (até 3 ciclos, mesma base de cálculo);
  se não fechar, 2–3 alternativas ao usuário.

## 6. Documentos
a. Peças modeladas: `export_builder_documents` gera caderno do construtor (pendências por momento,
   passos de corte conforme a ferramenta ou lista para a madeireira, folhas de traçagem, moldes 1:1 para
   contornos curvos, gabaritos de ângulo só para quinas reais), anexo técnico e, com `family=true`, a
   trilha da criança montada a partir das características do projeto. Pergunte a distância
   lâmina–borda da base da serra quando houver régua-guia (`guide_offset_mm`).
b. Sem peças modeladas ou partes não modeladas: `export_step_guide` (`validate_guide` antes), seguindo
   `../../references/documentacao-passo-a-passo.md`.
Inspecionar as páginas renderizadas e submeter a design-review antes de entregar.

## 7. Executar e fechar
PNG na conversa, PDFs e arquivos separados, pacote de retomada. Dizer a maturidade (M2/M3 = estudo) e o
que falta para comprar, cortar e usar. Na execução, fotos e ajustes reais voltam como nova revisão do
projeto ou do guia; o que mudou fica registrado.
