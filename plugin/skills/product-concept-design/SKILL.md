---
name: product-concept-design
description: "Conceba objetos físicos DIY com identidade visual, proporções, ergonomia, alternativas de forma e arranjo, antes do detalhamento CAD."
---

# Design de objetos físicos

Leia `../../references/regras-comuns.md`. Use quando o projeto é novo ou a forma importa; não imponha
rodada de conceito a ajuste dimensional simples.

- Definir função, uso, acesso, proporções e atributos que tornam o objeto reconhecível; separar
  essencial, opcional e futuro. Para crianças: medidas de uso, estabilidade, aprisionamento, tarefas.
- Explorar ao menos duas propostas de objeto completo que diferem de fato em forma ou arranjo, com
  consequências numéricas comparáveis (dimensões, massa estimada, forças de tombamento nos quatro
  sentidos, peças longas a cortar com as ferramentas do usuário).
- Croquis e silhuetas na mesma escala ajudam a escolher; imagem generativa só quando disponível e
  rotulada como conceito. Não medir pela imagem.
- Após a escolha: transformar atributos em componentes e dimensões no CAD; `review_concepts` e
  `link_concept` registram o que foi modelado, o que é só visual e o que está pendente.
- `render_solid` para perspectiva preenchida, vista de interior e explodido com deslocamentos
  explícitos; `render_model` como alternativa. Aparência não libera fabricação.
- Documentação: `../parametric-cad/engine/docs/design-visual-0.8.2de.md`.
