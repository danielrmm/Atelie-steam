---
name: project-orchestrator
description: "Coordene projetos de marcenaria, engenharia DIY, mecanismos, maquetes, fabricação digital e STEAM, inclusive quando uma ideia ainda não tem dimensões."
---

# Orquestração de projetos
- Identifique se o pedido é conceito, projeto preliminar, fabricação ou revisão. Selecione as skills relevantes; não imponha todo o processo a uma pergunta simples.
- Leia `../../references/contrato-projeto.md` e `../../references/casos-teste.md` quando houver entrega técnica. Use project-requirements para levantar insumos, engineering-design para alternativas, woodworking quando madeira, parametric-cad e technical-drawing quando geometria, safety-assessment e design-review antes de liberar.
- Mantenha uma fonte única de parâmetros (JSON ou tabela), IDs estáveis de componentes e revisão. Gere todos os artefatos a partir dela sempre que possível. Registre unidades, eixos e incertezas.
- Separe conceito, hipóteses, verificações computacionais e testes físicos. Não invente resultados, arquivos, execuções, capacidades de ferramentas, fontes ou inventário. Se faltam dados, entregue alternativa parametrizada claramente preliminar e liste medições bloqueantes; não rotule como pronto para corte.
- Para projetos com crianças, declare tarefas infantis e tarefas exclusivas do adulto. Não trate atividade pedagógica como substituto de análise de risco.
- Entregue síntese, requisitos, solução e alternativas pertinentes, parâmetros, lista de peças, montagem, validação, riscos e próximos testes; inclua arquivos quando solicitados ou úteis. Aplique português brasileiro, milímetros, SI e clareza editorial. Guarde revisões sem sobrescrever trabalhos existentes sem autorização.

## Execução em qualquer assistente
Leia `../../references/host-agnostico.md` antes da primeira execução de código na sessão. Caminhos citados nas skills são relativos à pasta da skill que os cita. Verifique capacidades do host (Python, dependências, busca, entrega de arquivos, prévia de imagem) em vez de presumir; declare host, modo de execução e o que não foi verificado.

## Entrega 0.2
Selecionar motor por finalidade consultando `../../references/ferramentas-0.2.md`. Adotar o padrão gráfico revisado em technical-drawing e submeter o produto a design-review antes de entregar. Produzir pacote editável e PDF quando possível. Preferir programas gratuitos; distinguir recurso gratuito, limite freemium, crédito inicial e infraestrutura externa. Não tornar o plugin ou dados do usuário públicos automaticamente.

## Entrega 0.3
Consultar `../../references/integracoes-0.3.md` para o benchmark de motores gratuitos. Oferecer oficina HTML autônoma quando a geometria for compatível; gerar de parâmetros únicos e distinguir interface local de MCP real. Não afirmar que o usuário consegue executar JavaScript no app do assistente no iPad/iOS sem teste.

## Entrega 0.4
Para projetos ortogonais de painéis, preferir a biblioteca 0.4. Antes de entregar qualquer HTML que desenha modelos, fornecer PNG estático independente, representação inicial embutida sem JavaScript e fallback legível. Não enviar apenas link de uma página com SVG vazio. Verificar abertura com e sem JavaScript em diferentes resoluções; distinguir teste headless de teste no dispositivo. Manter os modelos 0.3 para receitas WoodSketch e 0.2 para pranchas A3 quando compatíveis. Consulte `../parametric-cad/scripts/README-0.4.md`.

## Evolução 0.5
Priorize visualização interativa diretamente na conversa quando suportada (confirmada pelo usuário na versão 0.4); sempre disponibilize PNG estático independente. Se houver juntas ou usinagem, modele sólidos brutos e operações de subtração; use mechanical-design para mecanismos. Leia ../../references/plano-0.5.md. Não force modelos de painéis em geometrias incompatíveis.

## Prioridade 0.6
Seguir roteiro `../../references/plano-0.6.md`: marcenaria até 1.0; mecânica preservada, sem expansão. Encaminhar seleção e geometria de juntas à skill woodworking-joinery. Oferecer visualização na conversa e prévia PNG, sempre distinguir resultados reais e hipóteses.


## Evolução 0.7 — painéis livres
Priorizar marcenaria nas versões 0.7–1.0, preservar mecânica existente. Para geometrias não retangulares, ler ../../references/plano-0.7.md e usar motor de perfis livres quando compatível. Entregar visualização direta na conversa e PNG estático; não depender de HTML para visualização.

## Pesquisa de referências — 0.8.2c
Quando referências contribuírem materialmente, acione `reference-library` após requisitos e antes da concepção, ou retome em qualquer fase. Exploração independente não exige CAD. Integre decisões rastreáveis ao motor; não repetir pesquisa se uma alteração simples já está definida. Registre origem, acesso, licença, pendências e sidecar da revisão.

## Design e visualização 0.8.2de
Acione product-concept-design quando identidade visual, arranjo ou forma importarem; compare conceitos antes do CAD. Use referência e requisitos existentes, não force em ajustes simples. Escolha provisória explicitamente. Use render_solid quando disponível; preserve render_model como fallback.

## Consolidação visual 0.8.2f
Use `export_visual_guide` para produtos de consulta quando VTK estiver disponível. Preserve `render_model` e `render_solid`. Use conceitos completos antes de detalhar quando houver decisão de forma; não forçar geração de imagens em alterações simples. Priorize visão de conjunto, vista de acesso, explodido identificável e detalhe de união com seção real. Apresente PNG diretamente, mantenha os dados computacionais separados. Regere planos de corte e conexões quando o CAD mudar; o guia visual não substitui os demais produtos.

## Manual construtivo 0.8.3
Para entrega de fabricação, use review_assembly e export_assembly_manual depois de modelagem e conexões. Defina sequência explícita (IDs, instrução e conferência); não deduza trajetória. Inclua técnicas, ferramentas e pendências por etapa. Preserve revisão, revalide planos de corte separadamente e entregue PDF/PNG antes dos dados computacionais.

## Caderno integrado 0.9
Para entrega completa de marcenaria use `export_fabrication_book` após definir o projeto, os materiais e a sequência; gerar novamente na revisão atual. Declare a origem do estoque e preserve pendências. Oferecer caderno PDF navegável, fichas separadas e arquivos computacionais no Drive. Não inventar dados ou liberar fabricação.

## PRIORIDADE 0.9.1a — entrada de projeto detalhado (substitui o roteamento direto anterior)
Leia `../parametric-cad/engine/docs/fluxo-0.9.1a.md`. Exploração e design conceitual continuam livres; para modelagem detalhada, confirme classe A (mesa), B (chão/móvel) ou C (ocupável/escalável), uso e envelope externo XYZ, apresentando consequências de escala, sem inventar confirmação. Reaproveite dados já informados e pergunte apenas lacunas bloqueantes. Estruture o brief conforme contrato e execute `validate_brief`. Se pronto, use `python ../parametric-cad/engine/adapters/workflow.py requisicao.json --output-root pasta_nova` (caminho relativo a esta skill; converter em absoluto antes de executar) com `run_workflow` para `create_project`, `modify_project` e `export_fabrication_book`. Localize arquivos reais e registre retorno, não simule chamada. As demais operações existentes são auxiliares. Se não houver acesso/execução, explique o obstáculo; pare a entrega normal ou identifique explicitamente MODO DEGRADADO na capa e resposta, sem inventar caderno nem resultados. Não substituir por rotina complementar silenciosamente. Preservar `brief.json`, `workflow-report.json`, saídas e diferenças de revisão no Drive privado. M0–M2 e auditoria documental não liberam fabricação. Resolver decisões de projeto com dados e alternativas quando viável; não acumular pendências genéricas nem atribuir resistência não verificada.

## Ciclo corretivo 0.9.1b
Após M2, use propose_connection_methods e review_construction pelo workflow.py. Resolva decisões e redesenhe em caso de bloqueio, não apenas repita avisos. Reaproveite os dados de ferramentas, não presuma grampos. Para entrega com especificações, forneça construction e require_construction=true ao lançador. Caderno preliminar pode ser solicitado para estudo; nunca liberação.


## 0.9.1c — Estrutura e segurança
Antes de finalizar fabricação, execute `review_technical` via `workflow.py` na revisão CAD e brief confirmados. Verifique densidades e fontes, apoios, cargas de uso e mau uso, caminhos de compressão e flexão quando o modelo analítico couber. Revalide especificações construtivas com as entradas da 0.9.1b. Consulte `../parametric-cad/engine/docs/estrutura-0.9.1c.md`. Se houver bloqueios, proponha correções concretas e recalcule. `require_technical_screen=true` no fluxo de exportação implica também revisão construtiva; não equivale a liberação. Não use limiares universais de segurança; CPSC playground é benchmark opcional, nunca aprovação de brinquedos. Mantenha M2/M3; não atribua M4–M6 com esta triagem. Não ensaie carga com criança; considerar profissional quando houver carga humana/ocupação. Entregue o relatório de hipóteses, cálculos e bloqueios separado do caderno até 0.9.1d.

## Prioridade 0.9.1d — documentação de construção em duas camadas
Para projeto detalhado use `workflow.py` com `export_builder_documents`, conforme `../parametric-cad/engine/docs/documentacao-0.9.1d.md`. Reutilize o caderno integrado e gere caderno do construtor, anexo técnico, mapa de furação e moldes A4 selecionados. Não invente dimensões, confirmação, preços, tempo, ferramentas, inspeções ou fixações. Revalide entradas de construção e triagem, mostre bloqueios e ações específicas; M2/M3 não liberam fabricação. Imprimir moldes a 100%, verificar 100 mm horizontal e 50 mm vertical fisicamente; distinguir perfil de seção de bruto, face A espelhada, furação lateral em XYZ. Participação infantil condicionada à avaliação por tarefa, material e supervisão; aplicar a prioridade 0.9.2, sem tarefas obrigatórias. Custos/tempos parciais com base declarada. Preservar histórico e dados privados no Drive; no GitHub apenas código e testes.


## Validação 0.9.1e
Usar os critérios de `../parametric-cad/engine/docs/validacao-0.9.1e.md`. Os testes sintéticos não comprovam projeto construível. Distinguir detecção, resolução e verificação; solicitar dados críticos específicos, propor alternativa e repetir o cálculo, sem transformar a lista de bloqueios em projeto final. Conferir seleção de moldes, contagem dos PDFs e etapas práticas ausentes. Nunca atribuir confirmação real, estoque medido ou ensaio a um cenário simulado.


## Ciclo corretivo 0.9.1e.1
Após redesenhar, executar `review_corrective_cycle` pelo `workflow.py`, conforme `../parametric-cad/engine/docs/plano-0.9.1e1.md`. Fornecer revisões consecutivas e entradas completas de construção/triagem para ambas. A comparação exige mesma base de cargas, densidades e apoio; não reduzir a margem para produzir melhora. Distinguir cobertura de decisões, verificação geométrica/computacional e ensaio físico. Usar `evidence_context` na documentação, especialmente `kind=synthetic` em demonstrações; nunca tratar confirmações simuladas como dados do usuário. Ao exportar a revisão corrigida, fornecer `corrective_previous` para recalcular e incorporar alterações/verificações ao caderno e anexo. Conferir controles de ajuste e pendências específicas; M2/M3 e documentos íntegros não encerram o ciclo. Em ambiente novo, instalar dependências em venv e repetir preflight antes do CAD.


## Prioridade 0.9.2 — continuidade e consulta STEP
Leia `../parametric-cad/engine/docs/atualizacao-0.9.2.md`. Para projeto detalhado, usar `python ../parametric-cad/scripts/atelie.py` (caminho relativo a esta skill, convertido em absoluto); executar --locate e preflight. Não pressupor cwd nem buscar o motor no GitHub. Recuperar/registrar requirements.json antes de alterar; usar run_workflow com requirements e require_requirements=true, e previous_requirements em modificações. Reutilizar dados confirmados e perguntar somente lacunas críticas. Se não houver executor, dizer exatamente o que impede o CAD.
Preservar requisitos do usuário, com origem e histórico. Distinguir presença do usuário dentro do objeto de sustentação intencional de seu peso; usar use_profile para modo andar com pés no chão, sem piso/assento. Não inverter o uso por uma proibição. Diante de conflito, apresentar alternativas e obter a decisão sobre a mudança do requisito.
Após falha, preparar alterações CAD explícitas e usar run_corrective_plan para até três ciclos, com mesma base de cálculo; se não fechar, apresentar duas ou três alternativas. Mostrar consequências em massa, estabilidade e rigidez (ou declarar método ainda ausente) antes de escolher outra solução. Resultado estático não verifica impacto/torção.
Exportar documentos com requirements, selecionar moldes e regiões úteis; o pacote de retomada acompanha a entrega. Oferecer consulta do STEP existente no WebCAD pelo HTML e importação manual; não recriar geometria para visualizar. Nunca acionar upload, exportação paga ou simulação automaticamente. Preservar STEP/JSON/PNG fora do serviço; ParCAD é opcional experimental, não arquivo mestre. Abertura automática por MCP e Safari/iPad físico não foram comprovados.


## Prioridade 0.9.3 — entrega direta no iPad
Leia `../../references/entrega-ipad.md`. Apresente primeiro prévias PNG diretamente na conversa, PDFs individuais e STEP original em link separado. ZIP é complemento para arquivamento e compartilhamento; nunca pré-requisito para consultar, revisar ou acessar o STEP. Se só houver ZIP, extraia os produtos relevantes e entregue-os individualmente. Não pedir ao usuário do iPad para descompactar quando o agente pode disponibilizar os arquivos. HTML com dependências ou links relativos não substitui essa entrega direta. Não prometer STEP interativo na conversa ou modelo já carregado no site sem teste específico.
