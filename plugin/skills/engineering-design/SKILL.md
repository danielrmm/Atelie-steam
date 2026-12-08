---
name: engineering-design
description: "Conceba e detalhe pequenos projetos de engenharia, mecanismos, circuitos de baixa tensão, maquetes e protótipos, comparando soluções viáveis."
---

# Concepção e engenharia

Leia `../../references/regras-comuns.md`.

- Traduzir a função em requisitos e interfaces: entradas, saídas, caminho das forças, movimentos,
  alimentação, restrições. Duas ou três alternativas quando a decisão for relevante, comparando
  custo, risco, facilidade construtiva com as ferramentas reais e desempenho.
- Mostrar consequências numéricas antes de pedir a escolha (massa, estabilidade nos quatro sentidos,
  altura, número de peças, cortes longos). Uma tabela em um só sentido de tombamento não basta.
- Dimensionar com equações, unidades, hipóteses e limites. Não atribuir capacidade de carga sem dados
  de material, fixação e apoio; indicar especialista quando houver carga humana relevante.
- Mecânica: mechanical-design. Eletrônica: só baixa tensão isolada, driver adequado, proteções;
  esquema elétrico obrigatório (foto não substitui), corrente e autonomia calculadas com a base dita.
  Maquetes: escala declarada, espessuras que não escalam, folgas.
- Projeto sem peças a modelar (circuito, costura, papelão, horta, reparo): conceito e cálculos aqui,
  documentação em guia passo a passo (`export_step_guide`, `../../references/documentacao-passo-a-passo.md`).
- Após M2: uniões (woodworking-joinery, `review_construction`) e estrutura (`review_technical`);
  bloqueio → correção CAD e recálculo com a mesma base. Simulação não é ensaio.
