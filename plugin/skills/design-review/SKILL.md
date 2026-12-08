---
name: design-review
description: "Audite projetos e artefatos de engenharia, marcenaria e STEAM, verificando dimensões, geometria, fabricação, segurança e documentação."
---

# Revisão de engenharia

Leia `../../references/regras-comuns.md`.

1. **Requisitos e premissas primeiro.** Conferir origem de cada requisito (user/proposal/assumption);
   valor proposto pelo agente não pode aparecer como do usuário.
2. **Recalcular de forma independente** dimensões, massa e estabilidade principal; conferir que a
   estabilidade foi avaliada nos quatro sentidos.
3. **Cruzar a mesma revisão** (hash): CAD, BOM, plano de corte, passos de corte, conexões, triagem e
   documentos. Contagem de peças, área, kerf, margens, rotações.
4. **Construtibilidade para o usuário real:** ferramentas confirmadas, cortes executáveis com elas,
   alertas face × topo tratados, peças de ajuste marcadas `fit_on_assembly`, espessura medida.
5. **Documentos renderizados, página a página:** sobreposição de texto, cotas com decimais
   impraticáveis, pendências repetidas, esquemas genéricos que não correspondem à junta, JSON cru,
   títulos em inglês, tarefas infantis vagas. Guias passo a passo: passos curtos com imagem do
   processo, conferência em cada passo, esquema elétrico em circuitos, segurança antes dos passos.
6. **Classificar achados:** bloqueante, maior, menor, oportunidade. Corrigir, repetir os testes,
   registrar antes/depois. Não declarar aprovação com bloqueante aberto.
7. **Status** só com evidência: `preliminar`, `verificado geometricamente`, `pendente de ensaio físico`,
   `testado fisicamente`. Avaliação humana, impressão, iPad e ensaio só contam quando executados.
