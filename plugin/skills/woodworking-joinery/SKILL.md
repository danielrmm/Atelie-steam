---
name: woodworking-joinery
description: "Selecione, modele e revise juntas e encaixes de marcenaria, cavilhas e interfaces de fixação, considerando material, ferramentas, geometria, desmontagem e segurança."
---

# Juntas e uniões

Leia `../../references/regras-comuns.md` e `../../references/juntas-0.6.md`.

- Escolher pela função e pelas ferramentas reais, não pela complexidade visual. Comparar duas soluções
  quando houver escolha relevante e dizer por que uma foi excluída.
- `propose_connection_methods` lista os contatos e classifica cada um em face–face ou face–topo
  (`contact_type`). Parafuso em topo de chapa ≤ 15 mm gera o alerta `face_edge_thin` com a alternativa
  `cleat` (sarrafo); tratar o alerta antes de M3.
- Cada decisão: função, técnica, adesivo, preparação, prensagem/cura, fixador, furação, ferramentas,
  sequência a seco, inspeção e limites. `review_construction` registra M3 declarativo; ferragens
  nominais não são especificação de catálogo.
- Sarrafo proposto precisa virar sólido no CAD (`model_connections`) e entrar no plano de corte; parafuso
  precisa de ferragem modelada (`model_hardware`) e item do catálogo com fonte. Sem isso, M3 não fecha.
- `propose_connection_methods` também lista `fit_on_assembly`: peças cujo topo encosta em dois painéis
  opostos; registrar `cut_mode: fit_on_assembly` com reserva e controle de medida.
- Juntas usinadas de amostra: `../parametric-cad/scripts/marcenaria.py` e `detalhes_caixa.py`; exportar
  STEP, reimportar e conferir. Envelope de parafuso não é furo piloto.
- Não adotar mínimos universais de borda/engajamento; testar em retalho. Não presumir grampos.
