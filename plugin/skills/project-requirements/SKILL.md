---
name: project-requirements
description: "Levante requisitos, dimensões, inventário de materiais, ferramentas, restrições e critérios de aceitação de projetos físicos."
---

# Requisitos e inventário
1. Especifique finalidade, ambiente, usuário, cargas/uso, dimensões externas ou internas, restrições e critério de sucesso. Diferencie obrigatórios, desejáveis e negociáveis.
2. Inventarie materiais por ID, quantidade, comprimento, largura, espessura real, espécie/tipo se conhecida, condição, orientação do veio, defeitos e origem. Foto sem escala não fornece medidas confiáveis. Mesmo com escala, confirme medidas antes de corte.
3. Registre ferramentas, capacidade de corte e furação, largura real do corte (kerf), tolerância, orçamento, experiência, supervisão e EPI adequado. Para eletrônica registre tensão, corrente, fonte, torque, carga e interface.
4. Classifique cada parâmetro: confirmado pelo usuário, medido, referência externa, hipótese de projeto, calculado ou pendente. Use unidade explícita e fonte. Não converta hipótese em medição.
5. Pergunte apenas informações que bloqueiam a próxima etapa; se viável, prossiga com cenário ilustrativo explicitamente identificado. Use `../../references/ficha-projeto.md` e `../../references/parametros-exemplo.json` como modelos, nunca como dados reais.
6. Defina critérios verificáveis (encaixe, volume interno, estabilidade, ausência de arestas, resistência quando justificável). Revalide mudanças e mantenha registro.

## Referências externas — 0.8.2c
Use reference-library para classificar fatos da fonte, estimativas e propostas; medidas de foto sem escala e dimensões não acessadas são pendentes. Confirme recursos e participação infantil, sem presumir que ferramentas de tutorial estejam disponíveis.

## 0.9.1a — ficha estruturada e confirmação
Use `../parametric-cad/engine/docs/fluxo-0.9.1a.md` e `validate_brief` antes de detalhar. Classe A/B/C interna, confirmação explícita de finalidade/escala e envelope externo XYZ; classe C exige uso ocupável/escalável e ergonomia confirmada, cargas humanas declaradas. Classe B também pode suportar pessoas e exigir travamento/ancoragem. Não presumir apoio, ferramentas, usuários ou dimensões reais; registre fonte de cada dado. Orçamento/prazo podem permanecer pendentes quando não bloqueiam a próxima etapa. Não exigir formulário extenso de ideias simples; aproveite a conversa e mostre consequências de escala antes de confirmar.

## Ciclo corretivo 0.9.1b
Além do brief, registre material medido ou catálogo/cotação com evidência, dimensões reais e tolerâncias, capacidade de corte e furação. Não confunda disponibilidade nominal com estoque real. Reuse dados confirmados.


## 0.9.1c — Estrutura e segurança
Antes de finalizar fabricação, execute `review_technical` via `workflow.py` na revisão CAD e brief confirmados. Verifique densidades e fontes, apoios, cargas de uso e mau uso, caminhos de compressão e flexão quando o modelo analítico couber. Revalide especificações construtivas com as entradas da 0.9.1b. Consulte `skills/parametric-cad/engine/docs/estrutura-0.9.1c.md` no pacote. Se houver bloqueios, proponha correções concretas e recalcule. `require_technical_screen=true` no fluxo de exportação implica também revisão construtiva; não equivale a liberação. Não use limiares universais de segurança; CPSC playground é benchmark opcional, nunca aprovação de brinquedos. Mantenha M2/M3; não atribua M4–M6 com esta triagem. Não ensaie carga com criança; considerar profissional quando houver carga humana/ocupação. Entregue o relatório de hipóteses, cálculos e bloqueios separado do caderno até 0.9.1d.


## Prioridade 0.9.2 — registro e modos de uso
Consultar `../parametric-cad/engine/docs/atualizacao-0.9.2.md`. Manter requirements.json versionado com IDs, origem, estado, texto e vínculos aos valores do brief. Relê-lo a cada revisão e preservar sua ancestralidade com previous_requirements. Mudança/retirada de requisito do usuário exige sua decisão registrada; não substituir o registro anterior por uma nova lista. Retomar a partir dos arquivos, sem prometer memória automática.
Separar classe dimensional, usuário dentro/fora, mobilidade e suporte do peso. No modo foot_propelled confirmado, usuário dentro com pés no chão pode ter occupiable=true e human_load=false, sem piso/assento e sem ancoragem fixa. Isso não dispensa carga incidental, mau uso, ergonomia e análise específica. Não usar hipótese para inventar medida, ferramenta ou confirmação real.

## Manual ilustrado 0.9.4
Registre a estatura real da criança, a postura de uso (em pé, sentada, ajoelhada) e se a base precisa ser trocável no futuro (rodas). Peça a espessura medida da chapa e as ferramentas que a pessoa já tem, para separar compras essenciais, ferramentas e opcionais por loja.
