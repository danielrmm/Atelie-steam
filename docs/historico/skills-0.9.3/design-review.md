---
name: design-review
description: "Audite projetos e artefatos de engenharia, marcenaria e STEAM, verificando dimensões, geometria, fabricação, segurança e documentação."
---

# Revisão de engenharia
- Revisar requisitos e premissas antes de avaliar a solução. Conferir IDs, unidades, equações, dimensões internas/externas, tolerâncias e lista de peças. Recompor dimensões com cálculo independente; diferenciar contato de interferência.
- Inspecionar desenho, modelo, BOM e plano de corte cruzando mesma revisão; verificar contagem, área, kerf, margens, rotações permitidas, sequência de montagem, acesso a fixadores e ferramentas, material e condições de uso. Verificar funcionalidade e segurança com safety-assessment.
- Testar artefatos executáveis realmente disponíveis. Registrar comando, entradas, saída, erros e critérios. A renderização e uma malha fechada não comprovam resistência nem segurança. Faça inspeção visual além de testes numéricos quando possível.
- Classifique achados: bloqueante (impede fabricação/uso), maior (afeta função, precisão ou fabricação), menor (documentação), oportunidade. Corrija, repita testes e registre antes/depois; não declare aprovação se houve bloqueante não resolvido.
- Relatório final: matriz critério/evidência/status; status `preliminar`, `verificado geometricamente`, `pendente de ensaio físico` ou `testado fisicamente` apenas com evidência. Não atribuir status de certificação. Use `../../references/casos-teste.md` e `../../references/contrato-projeto.md`.

## Portão de qualidade visual 0.2
- Verificar cada prancha renderizada: enquadramento, contraste, texto, linhas de cota, escala, IDs, orientação, visibilidade da abertura e das peças na explodida. Corrigir sobreposição, corte e ambiguidades antes da entrega. Não chamar de desenho executivo se dados de junta, fixação, tolerância ou segurança faltarem.
- Reimportar STEP e conferir número de sólidos, volume e limites; executar auditoria DXF e verificar cotas; comparar BOM/contornos/plano de corte com o modelo. Informar quais checagens foram realmente feitas. Revisão visual não substitui dimensionamento mecânico nem protótipo físico.

## Verificação 0.3
Cruzar resultados de cada interface ou adaptador com a fonte de parâmetros; testar nominal, alteração dimensional, dados inválidos e estoque insuficiente. Testar responsividade e erros de execução; renderizar etapas e conferir textos/IDs. Declarar motor, versão, caso e nível de evidência; separar avaliação documental de execução, integração ao ChatGPT e teste físico. Não validar construção só porque projeção ou cálculo funcionou.

## Teste de regressão 0.4
Executar `../parametric-cad/scripts/test_biblioteca.py` quando a biblioteca mudar. Verificar PNG embutido e carregado sem JavaScript, fallback e ausência de overflow; testar seleção de modelos, dimensões, estágios, explodido, estoque insuficiente, parâmetros inválidos e reimportação STEP. Conferir contagens, volumes, IDs, margens, kerf e interferências. Registrar quando file:// é bloqueado, se HTML foi injetado e dispositivo não testado. Renderização aproximada pode apresentar artefatos de oclusão.

## Evolução 0.5
Testar operações booleanas, volumes removidos versus cálculos analíticos, validade dos sólidos, reimportação STEP, limites de furos, folgas, interferências de montagem e cinemática amostrada. Distinguir validação de geometria, amostragem de movimento e ensaio físico. Registrar testes aprovados e falhas sem extrapolar. Para novos projetos, repetir casos inválidos e variações. Verificar visualização no host quando possível; confirmação do laboratório 0.4 não garante funcionamento de futuras interfaces.

## Revisão 0.6
Conferir furos, seção residual, perfis complementares e ordem de montagem; checar área de perfis vezes espessura contra sólidos e auditoria DXF. Conferir interferência volumétrica e reimportação STEP. Não aprovar junta por ausência de interferência apenas. Fixações, esforços e processo permanecem independentes.


## Evolução 0.7 — painéis livres
Testar eixos locais, perfis autocruzados, aberturas tangentes ou externas, sobreposição, IDs e dimensões. Distinguir projeções de arestas visíveis do CAD e representação esquemática da conversa. Zero interferência nominal não prova trajetória de montagem, resistência ou segurança.

## Referências externas — 0.8.2c
Conferir rastreabilidade, afirmações e lacunas, adequação das alternativas, direitos de imagens e identidade do sidecar com revisão/hash. Não tratar fonte externa como certificação nem pesquisa planejada como executada.

## Design e visualização 0.8.2de
Conferir identidade do objeto, distinção real das alternativas, legibilidade das vistas, oclusão, coerência dos IDs, sidecar e hash. PNG e GLB não validam segurança ou resistência. Se imagem conceitual divergir do CAD, declare e corrija.

## Consolidação visual 0.8.2f
Conferir relatório guia-visual.json e hash da revisão, materiais ilustrativos, IDs visíveis/ocultos, chamadas e setas, seções e tabelas de coordenadas. Corrigir imagens ilegíveis antes da entrega. Uma seta inversa não é prova de montagem; seção 2D não prova resistência. Não usar conceito gerado para verificar geometria. Se VTK não disponível, declarar fallback e não inventar imagens. Status de fabricação permanece independente.

## Manual construtivo 0.8.3
Conferir cobertura de IDs exatamente uma vez, integridade de relatórios e hash, contatos sem decisão, acessórios não disponíveis, fixadores e bores, detalhes e legibilidade do PDF. Não confundir ordem nominal com trajetória, nem relatório de pendências com liberação. Revisar em retalhos e montagem a seco por adulto.

## Caderno integrado 0.9
Use `audit_fabrication_book` para conferir identidade, hashes, materiais recalculados e cobertura de etapas/fichas. Integridade documental não equivale a completude das decisões, materiais disponíveis, trajetória ou resistência. Revisar pendências e declarar o que falta.

## 0.9.1a — revisão de maturidade e execução
Confira brief, classe/envelope confirmados, hash e relatório real do `workflow.py`. Estados bloqueados/em execução não são conclusão; se o caderno for alternativo, exigir modo degradado na capa e resposta. M0 ideia, M1 entrada para modelagem, M2 geometria; integridade documental é indicador separado. M3–M6 ainda não automatizados. Conferir histórico apenas entre revisões disponíveis, sem inventar. Não alterar flag de fabricação para aprovar sem critérios e evidências.

## Ciclo corretivo 0.9.1b
Recalcule contatos e valide materiais, decisões, ferragens, tolerâncias e registros de revisão. Verifique que os cálculos de ajuste correspondam à função e peças reais. M3 é completude declarativa limitada, não resistência, ensaio, estabilidade ou aprovação. Não aprovar com pendências nem confundir caderno preliminar com executivo.


## 0.9.1c — Estrutura e segurança
Antes de finalizar fabricação, execute `review_technical` via `workflow.py` na revisão CAD e brief confirmados. Verifique densidades e fontes, apoios, cargas de uso e mau uso, caminhos de compressão e flexão quando o modelo analítico couber. Revalide especificações construtivas com as entradas da 0.9.1b. Consulte `skills/parametric-cad/engine/docs/estrutura-0.9.1c.md` no pacote. Se houver bloqueios, proponha correções concretas e recalcule. `require_technical_screen=true` no fluxo de exportação implica também revisão construtiva; não equivale a liberação. Não use limiares universais de segurança; CPSC playground é benchmark opcional, nunca aprovação de brinquedos. Mantenha M2/M3; não atribua M4–M6 com esta triagem. Não ensaie carga com criança; considerar profissional quando houver carga humana/ocupação. Entregue o relatório de hipóteses, cálculos e bloqueios separado do caderno até 0.9.1d.

## Prioridade 0.9.1d — documentação de construção em duas camadas
Para projeto detalhado use `workflow.py` com `export_builder_documents`, conforme `docs/documentacao-0.9.1d.md`. Reutilize o caderno integrado e gere caderno do construtor, anexo técnico, mapa de furação e moldes A4 selecionados. Não invente dimensões, confirmação, preços, tempo, ferramentas, inspeções ou fixações. Revalide entradas de construção e triagem, mostre bloqueios e ações específicas; M2/M3 não liberam fabricação. Imprimir moldes a 100%, verificar 100 mm horizontal e 50 mm vertical fisicamente; distinguir perfil de seção de bruto, face A espelhada, furação lateral em XYZ. Participação infantil condicionada à avaliação por tarefa, material e supervisão; aplicar a prioridade 0.9.2, sem tarefas obrigatórias. Custos/tempos parciais com base declarada. Preservar histórico e dados privados no Drive; no GitHub apenas código e testes.


## Validação 0.9.1e
Usar os critérios de `parametric-cad/engine/docs/validacao-0.9.1e.md` (relativos à raiz skills). Os testes sintéticos não comprovam projeto construível. Distinguir detecção, resolução e verificação; solicitar dados críticos específicos, propor alternativa e repetir o cálculo, sem transformar a lista de bloqueios em projeto final. Conferir seleção de moldes, contagem dos PDFs e etapas práticas ausentes. Nunca atribuir confirmação real, estoque medido ou ensaio a um cenário simulado.


## Prioridade 0.9.2 — testar a intenção e a entrega
Consultar `../parametric-cad/engine/docs/atualizacao-0.9.2.md`. Confrontar requisitos ativos, perfil de uso, geometria, montagem e restrições do caderno. Conferir continuidade do registro anterior; não aceitar inversão silenciosa de requisito. Casos móveis precisam de cobertura própria, sem tratar cálculo estático como teste de colisão ou curva.
Verificar que o ciclo altera CAD e recalcula; falhas permanecem no histórico e geram correção ou alternativas. Não exigir aprovação fictícia para encerrar a entrega de estudo. Conferir desenhos, ligações, ajustes, compras/tempo com base, regiões de moldes e pacote de retomada. Não chamar catálogo nominal de disponibilidade regional confirmada.
Testar preparo do STEP sem alterar bytes, identidade/contagem e consulta offline; separar isso do teste externo no WebCAD. Avaliação humana, impressão e iPad real só contam quando executados.


## Prioridade 0.9.3 — entrega direta no iPad
Leia `../../references/entrega-ipad.md`. Apresente primeiro prévias PNG diretamente na conversa, PDFs individuais e STEP original em link separado. ZIP é complemento para arquivamento e compartilhamento; nunca pré-requisito para consultar, revisar ou acessar o STEP. Se só houver ZIP, extraia os produtos relevantes e entregue-os individualmente. Não pedir ao usuário do iPad para descompactar quando o agente pode disponibilizar os arquivos. HTML com dependências ou links relativos não substitui essa entrega direta. Não prometer STEP interativo na conversa ou modelo já carregado no site sem teste específico.
