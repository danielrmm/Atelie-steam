---
name: engineering-design
description: "Conceba e detalhe pequenos projetos de engenharia, mecanismos, circuitos de baixa tensão, maquetes e protótipos, comparando soluções viáveis."
---

# Concepção e engenharia
- Traduzir a função em requisitos e interfaces: entradas, saídas, caminho das forças, movimentos, alimentação e restrições. Esboçar duas ou três alternativas se houver decisão relevante; comparar disponibilidade, custo, risco, manutenção, facilidade construtiva e desempenho.
- Escolher geometria e materiais coerentes com processo real; dimensionar com equações, unidades, hipóteses e limites. Não atribuir capacidade de carga sem dados de material, fixação, apoios e condições; indicar necessidade de especialista para riscos estruturais relevantes.
- Mecânica: diagramar eixos, mancais, folgas, batentes, transmissão e interferências ao longo do curso. Para par de engrenagens externas de mesmo módulo, d=m*z, a=m*(z1+z2)/2, razão de velocidades em magnitude z1/z2; verificar perfil, pressão, backlash, torque e proteção; círculo primitivo não é perfil de fabricação.
- Eletrônica: somente protótipos de baixa tensão isolados para atividades educativas; verificar tensão, polaridade, corrente de pico/bloqueio, especificações de fonte, driver, proteção e dissipação. Não ligar motor diretamente a GPIO sem verificar driver; não orientar crianças a operar rede elétrica, baterias danificadas ou ferramentas perigosas.
- Maquetes: explicitar escala, espessura que não escala, folgas e adesivo compatível. Fabricação digital: checar limites da máquina, material, orientação, tolerância, processo e riscos. Simulação não equivale a ensaio físico.
- Use cálculo executável quando disponível, verifique unidades e ordem de grandeza. Registre a alternativa escolhida e por quê. Liste interfaces, BOM, testes funcionais e limites. Para casos simples, use os exemplos em `../../references/casos-teste.md`.

## Referências externas — 0.8.2c
Use reference-library para comparar soluções e transferir princípios, não copiar planos. Riscos bloqueantes não são compensados por custo; justificar alternativas e recalcular todas as dimensões, cargas e interfaces.

## Design e visualização 0.8.2de
Separe conceito de dimensionamento. Transforme atributos em geometria e registre quais permanecem apenas visuais ou pendentes. Use review_concepts e link_concept; não atribua aprovação estética automática.

## 0.9.1a — resolver requisitos antes do CAD
Use brief de classe/escala confirmados; apresente consequências da alternativa e proponha decisões fundamentadas, alternativas e dados específicos faltantes. Identifique carga humana inclusive em classe B, uso previsível, condições de instalação, dimensões e restrições. Não deduza resistência do CAD. M2 não resolve M3; dimensionamento de juntas e verificações estruturais serão incrementos corretivos próprios.

## Ciclo corretivo 0.9.1b
Leia engine/docs/construtibilidade-0.9.1b.md na skill parametric-cad. Proponha e compare técnicas por função, materiais, ferramentas e riscos; use triagem de comprimento somente com critérios contextualizados. Vincule tolerâncias à geometria e processo. Revise decisões com CLI, preserve M3 declarativo e não prometa resistência.


## 0.9.1c — Estrutura e segurança
Antes de finalizar fabricação, execute `review_technical` via `workflow.py` na revisão CAD e brief confirmados. Verifique densidades e fontes, apoios, cargas de uso e mau uso, caminhos de compressão e flexão quando o modelo analítico couber. Revalide especificações construtivas com as entradas da 0.9.1b. Consulte `skills/parametric-cad/engine/docs/estrutura-0.9.1c.md` no pacote. Se houver bloqueios, proponha correções concretas e recalcule. `require_technical_screen=true` no fluxo de exportação implica também revisão construtiva; não equivale a liberação. Não use limiares universais de segurança; CPSC playground é benchmark opcional, nunca aprovação de brinquedos. Mantenha M2/M3; não atribua M4–M6 com esta triagem. Não ensaie carga com criança; considerar profissional quando houver carga humana/ocupação. Entregue o relatório de hipóteses, cálculos e bloqueios separado do caderno até 0.9.1d.
