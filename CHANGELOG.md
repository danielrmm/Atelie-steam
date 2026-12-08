# Histórico
- 0.7.2: base unificada, contrato JSON 1.0 e interface local de operações; workflows preparados, oficina de referência 0.4. O plugin instalado permanece 0.7.0.
- 0.7.1 (transição): consolidação de arquivos, regressões, organização proposta e app de referência da 0.4.
- 0.7: composição de painéis livres, inclinações e recortes.
- 0.6: nove juntas e fixação por parafuso; caixa dentada.
- 0.5: usinagem, juntas e primeiro mecanismo (mecânica suspensa).
- 0.4: biblioteca de quatro famílias, prévia estática e laboratório na conversa.
- 0.3: oficina paramétrica e receita WoodSketch não validada externamente.
- 0.2: pranchas, STEP e DXF.
- 0.1: metodologia, requisitos, segurança, CAD inicial.

## 0.7.6 — Fluxo conversacional local
- Operação `render_model` com projeções CAD reais e PNG estático; teste específico de casa, peça livre, preservação de revisão e rejeição de dados inválidos/sobrescrita.
- Demonstração de criação/revisão de estante por comandos JSON, exportação de ambas as revisões e validação geométrica. Não é integração MCP remota.

## 0.8 — Inventário e fabricação (primeiro incremento)
- Contrato de estoque individual e ferramentas, triagem declaratória de processos; alocação retangular guilhotinada em múltiplos retalhos, com material, espessura, margem, kerf, orientação, rotação, sobras e peças não alocadas.
- Cinco operações novas na CLI, incluindo comparação de alternativas e exportação gráfica do plano; 18 testes específicos incorporados à regressão. Exemplo fictício de estante em quatro larguras.
- Sem baixa automática do estoque, otimização global, nesting de polígonos ou validação física. Plugin instalado e oficina web 0.4 não atualizados nesta rodada.

## 0.8.1 — Conexões e integridade de entrega
- Contatos planares por pares de sólidos, registro explícito das soluções candidatas, ferramenta faltante e reforço não modelado.
- Guia PDF com ilustrações vetoriais didáticas próprias e auditoria de consistência entre revisão, conexões e plano de corte.
- 13 novos testes locais e 18 testes de fabricação aprovados. Nenhuma alteração de geometria do motor nem integração MCP.

## 0.8.2 — Conexões físicas (incremento inicial)
- Sarrafos de seção quadrada e posicionamento explícito, validação de contatos e interferências; revisão independente e inclusão no BOM.
- Furações passantes em painéis planos; sem especificação automática de fixadores ou furação cega. Planejamento linear de sarrafos de seção comprada pronta.
- Guia de conexões agora identifica IDs dos reforços. Doze novos testes específicos adicionados à regressão. Não valida resistência ou montagem física.

## 0.8.2b
- Furos cilíndricos espaciais reais, com validação de entrada e volume removido.
- Envelopes nominais de parafuso, cavilha e cantoneira; registro de engajamento intencional, BOM separado, exportação e guia didático.
- Auditoria de identidade das ferragens e regressão adicional; não constitui projeto executivo.

## 0.8.2c — Biblioteca de referências
- Skill transversal, registro configurável de fontes, seis operações locais de planejamento, análise, comparação, catálogo e rastreabilidade. Sem API ou scraper, sem mudança no schema CAD. 18 testes iniciais; regressão remota a executar.


## 0.8.2de
0.8.2de: skill de conceito, review_concepts/link_concept, render_solid com VTK headless opcional, GLB e folha de componentes; 12 testes novos.

### 0.8.2f
- Consolidado fluxo de conceito completo e guia visual reutilizável com acabamento, explodido identificado, seção/recorte de união e fichas por perfil.
- Regressão gráfica com Mesa/EGL no runner.
- 11 testes específicos novos; documentação executiva integral permanece em 0.8.3.

## 0.8.3
- `review_assembly` e `export_assembly_manual`, sequência explícita e cobertura de peças, conexões e ferragens revalidadas.
- PDF por etapas, duas vistas CAD, detalhes de seção, esquemas didáticos e fichas separadas, pendências e tarefas familiares.
- 14 novos testes; nenhum novo motor CAD ou alteração do schema.

## 0.9.0
Adiciona plan_materials, export_fabrication_book e audit_fabrication_book; integra módulos existentes e preserva contratos. 11 testes novos; dependência pypdf para composição do caderno. Integridade não libera fabricação.

## 0.9.1a
- Lançador stdlib de preflight e execução nativa com evidência local, falha explícita e estado persistido durante execução.
- Brief estruturado, classe e envelope confirmados, requisitos por uso, maturidade M0–M2 e registro de diferenças entre revisões.
- `verify_project` acrescenta hash e limites XYZ, preservando interface existente.
- Testes e fluxo de agente atualizados; aprovação de fabricação não automatizada.

## 0.9.1b
- Catálogo comercial inicial referenciado; pesquisa nominal, intervalos de tolerância e triagem dimensional de parafusos.
- Propostas por contato, revisão construtiva vinculada ao CAD, materiais, ferramentas, conexões, ferragens revalidadas e ajustes.
- M3 de completude declarativa, revisão nativa pelo lançador e gate opcional de caderno com coerência das entradas; não libera fabricação.

## 0.9.1c
- Massa e centro de gravidade dos sólidos, triagem de tombamento por polígono de apoio e cargas explícitas, caminho de compressão, flexão analítica restrita.
- Inventário de aberturas e registro de riscos por classe e uso, critérios rastreáveis e benchmark de playground opt-in.
- Cinco operações novas; revisão técnica integrada ao lançador e gate opcional de caderno; M2/M3 preservados, não libera fabricação.
- 28 testes específicos; relatórios separados, verificação física e estrutural completa pendentes.

## 0.9.1d
- export_print_templates, review_execution_plan, export_builder_documents, audit_builder_documents. Moldes vetoriais, documentos separados, validação de identidade e entradas; 17 testes específicos. Sem liberação de fabricação ou teste de impressão física.


## 0.9.1e — validação integrada
Quatro casos sintéticos e nove testes de aceitação; auditoria de documentos ampliada. Consulte `docs/validacao-0.9.1e.md`. Não encerrar o ciclo sem teste de host, engenharia resolvida e avaliação humana; 0.9.1e.1 prioriza essas lacunas.


## 0.9.1e.1 — ciclo corretivo demonstrável
Revisão nativa de duas revisões consecutivas, com base de cargas preservada, valores antes/depois e pendências separadas da verificação física. Demonstração de miniatura sintética com teto reposicionado, quatro contatos decididos e materiais/ensaios ainda pendentes. Documentação com contexto de evidência, comparativo incorporado e rodapé único. Empacotamento a partir do código canônico e teste no layout instalado. Não conclui a validação prática nem libera fabricação.

## 0.9.2 — Continuidade, correção e consulta STEP
- Registro de requisitos com vínculos ao brief, histórico, controle de versão e ancestralidade; perfil de uso distingue presença interna de suporte de peso no modo pés no chão.
- Lançador resolvido pelo pacote e preflight de scripts/dependências. Execução limitada a três alterações CAD explícitas com recálculo e alternativas; casos móveis e efeitos em massa/margem estática identificados.
- Caderno com finalidade, histórico, ajustes na montagem e atividades infantis avaliadas por tarefa; moldes de regiões nominais selecionadas.
- Pacote independente de retomada com STEP/JSON/PNG, manifesto e HTML estático; preparo de STEP existente sem recriar geometria, upload ou ações pagas.
- Testes de regressão, instalação e retomada sintética; não comprova resistência dinâmica, projeto físico, impressão calibrada ou iPad real.

## 0.9.4 — fase A (instruções, ambiente e entrada de dados)
- SKILL.md reescritos como estado atual (−69% de texto); histórico em `docs/historico/`; regras comuns em
  `plugin/references/regras-comuns.md`; AGENTS.md agnóstico de host.
- `tools/setup_env.sh` e comando de preparo no preflight; script incluído no pacote.
- Vocabulário canônico de ferramentas com sinônimos; campo `sheet` obrigatório nas classes B/C; formatos
  de compensado no catálogo.
- Requisitos com origem `proposal`, `confirm_requirements` e vínculos a parâmetros do CAD conferidos após
  criar/alterar a geometria. 17 testes novos em `adapters/test_094_inputs.py`.

## 0.9.4 — fase B (estabilidade e regras de marcenaria)
- Forças críticas de tombamento em ±X/±Y, altura do centro de massa, energia potencial e escorregamento
  com atrito declarado na triagem técnica.
- Componentes que não são madeira (lastro, pés, ferragens) no projeto: massa, render e lista.
- Contatos classificados face/topo; alerta `face_edge_thin`; sarrafo priorizado; candidatos a corte na
  montagem. Caso sintético da casa de boneca e 13 testes em `adapters/test_094_engine.py`.

## 0.9.4 — fase C (documentos para iniciante)
- Caderno: pendências agrupadas por momento, passos de corte, folhas de traçagem, gabaritos de ângulo,
  cotas de oficina a 0,5 mm, papel do adulto e tarefa da criança sem repetição.
- Manual: esquema em L só onde se aplica; alerta de topo fino como pendência.
- Anexo técnico em tabelas e português, com esquema de forças; sem chaves JSON.
- `adapters/builder_layout.py` e 16 testes em `adapters/test_094_documents.py`.

## 0.9.4 — fase D (trilha STEAM)
- `trilha-da-crianca.pdf` gerado com `family=true`: sessões com objetivo, pergunta, materiais, atividade,
  segurança, registro e dados reais do projeto; experimento de tombamento com maquete. 3 testes novos.

## 0.9.4 — fase E (generalização: qualquer tipo de projeto)
- Correção de sobreajuste à casa de boneca: curvas poligonais não geram gabaritos de ângulo; peças curvas
  vão para moldes 1:1; passos de corte conforme a serra declarada ou lista para a madeireira.
- Brief com `stock` (chapa, tábua, sarrafo, outro; quem corta); `sheet` continua válido.
- Estabilidade: pontos de aplicação (`force_points`), apoio em linha/ponto, rodas detectadas e sentido de
  rolagem marcado; ponto mais fraco por ponto e sentido.
- Trilha da criança montada pelas características do projeto (círculos, rodas, aberturas, ângulos).
- `step_guide.py`: guia passo a passo para projetos sem CAD de peças (circuito, costura, papelão, reparo),
  com PDF, Markdown e imagens; recusa tarefa de adulto atribuída à criança. Skills reescritas para o
  caminho ideia → execução. 20 testes em `adapters/test_094_generic.py`.
