# Interface local de operações — protótipo 0.7.5
Contrato JSON 1.0 para a família casinha 0.7 e conjuntos de perfis livres. Usa o motor CAD existente, sem reimplementar a geometria. Não é servidor MCP, API HTTP nem aplicação publicada. Requer Python e dependências do motor (CadQuery, Shapely, ezdxf) e jsonschema.

## Uso
Execute `python adapters/project_cli.py pedido.json --output-root exports` a partir da raiz. Cada pedido contém `operation` e `arguments`. A resposta é JSON: `{ "ok": true, "result": ... }` ou erro estruturado com código de saída 1.

- `create_project`: `project_id` e `parameters` ({} usa a casinha nominal), ou `parts` para modo livre; retorna revisão 1.
- `modify_project`: `project`, `expected_revision`, `changes`. Na casinha, alterações parciais dos parâmetros w,d,e,t,r,o,door; em modo livre, lista integral de parts. Retorna revisão seguinte sem alterar a entrada.
- `verify_project`: `project`; valida schema, coerência paramétrica, geometria, IDs e interferências. Não verifica resistência.
- `export_project`: `project`; gera pasta ID-Rnnn, STEP, CSV, DXF dos perfis, JSON e relatório, e impede sobrescrita do destino.

O campo thickness é comprimento de extrusão; blank é envelope estimado de madeira. DXF não é automaticamente um plano de corte. Revisões não são mantidas em banco: cabe ao chamador recuperar a última revisão persistida e fornecer o valor esperado; a proteção é local ao documento recebido. Não recebe caminhos de arquivos dentro de pedidos JSON. Não expor a rede sem autenticação, autorização, limites de recursos, isolamento de execução e controle persistente de concorrência.

Testes: `python adapters/test_project_cli.py`. O fluxo de demonstração em demo foi executado via subprocesso: criação, alteração, validação e exportação. Para usar os pedidos em outro ambiente, escolha um output-root novo. A interface está preparada para uso local a partir do repositório. Nenhum projeto pessoal deve entrar no GitHub público.

## Evolução 0.7.6 — visualização e execução por agente
`render_model` recebe `project` e gera uma pasta separada ID-Rnnn-visual (quatro SVG, quatro PNG e prancha PNG). Valida o mesmo contrato e sólidos antes de renderizar. Não altera a revisão, não sobrescreve o destino e não representa trajetória de montagem ou desenho executivo. Execute `python adapters/test_render_project.py` para os testes específicos.

`python examples/conversational_shelf.py pasta_nova` demonstra a criação e revisão de uma estante em modo livre, solicitando todas as operações por JSON à CLI, com exportação e visualização das duas revisões. O exemplo não é um novo motor; o chamador fornece perfis, origens e orientações. Para agentes: recupere a revisão vigente do projeto privado, confirme medidas, construa o pedido conforme o schema, execute a CLI em ambiente Python com dependências instaladas e grave os arquivos e a revisão no armazenamento autorizado. O ChatGPT pode realizar esse fluxo quando dispõe de execução Python e acesso aos arquivos; não há integração MCP ou sincronização automática ainda. Não publicar projetos pessoais no GitHub.

## 0.8 — Fabricação e inventário
- `validate_inventory`: `inventory` conforme `inventory.schema.json`. Cada ID de estoque identifica um retalho físico, não quantidade agregada; estados usable, reserved, inspect, discard. Eixos de veio x/y ou none (sem orientação confirmada); ferramentas declaram processos e estado.
- `assess_processes`: `inventory`, `processes` (nomes exatos); lista ferramentas declaradas disponíveis ou a inspecionar, não certifica capacidade ou segurança.
- `plan_cut`: `project`, `inventory`, `assignments` (mapa por ID de peça: material, grain a/b/none, rotate boolean). Configurações opcionais em mm: kerf=3, margin=5, allowance=0 por borda e thickness_tolerance=0. Bruto deve ser explicitamente declarado; não inferir a partir do perfil de extrusão. A tolerância de espessura só altera a compatibilidade da busca, não a geometria ou a validade da montagem. Exige material e espessura compatíveis, não mistura registros reservados/inspecionar/descartar. Grade conservadora de 0,1 mm: dimensões de estoque arredondadas para baixo; dimensões de bruto, margens e kerf para cima. Sobras inferiores ao kerf não são consideradas cortes viáveis. Sequência de cortes guilhotinados após esquadrejamento; coordenada `at` é início da faixa de kerf, não centro de ferramenta. Não modela defeitos internos, peças não retangulares, juntas, trajetória da serra ou capacidade de equipamento. Nenhum débito de estoque.
- `compare_alternatives`: alternativas já aceitáveis funcionalmente, cada uma com label, project e assignments; inventory e settings. Testa até 12 variantes, ordena por peças não alocadas, fração atendida, quantidade de placas, área utilizada e rendimento. Não compara requisitos funcionais nem altera o projeto automaticamente.
- `export_cut_plan`: mesmos argumentos de plan_cut; exporta JSON, CSV, PNG, SVG. Nova combinação de configurações exige outra pasta de saída; evita sobrescrita por projeto/revisão/estoque.

Executar `python adapters/test_fabrication.py` (18 testes) e `python examples/fabrication_demo.py pasta_nova` (estoque fictício, quatro larguras da mesma estante). O rendimento é área dos brutos alocados dividida pela área integral dos retalhos utilizados; sobras candidatas não são desperdício definitivo. Confirmar medidas reais, material, veio, margens, gabaritos e fixações. Registro de ferramentas não substitui análise de riscos. Inventário real permanece privado. O contrato é local; não há sincronização automática ou servidor MCP.

## 0.8.1 — Conexões e auditoria de entrega
- `review_connections`: project, records (lista de objetos parts: [id,id], method: glue/cleat/screw/angled/contact_only, rationale, reinforcements opcional com IDs existentes), available_tools (nomes normalizados, ex. serra, esquadro, grampos, furadeira, parafusadeira). Detecta contatos planares com área positiva em sólidos, não juntas com folga ou curva. Reforços declarados devem tocar os dois componentes. Registros duplicados e pares não detectados são rejeitados. O método é proposto pelo agente, não selecionado automaticamente.
- `export_connection_guide`: mesmos argumentos; PDF vetorial com mapa de interfaces, instruções e ilustrações didáticas originais, JSON e proteção contra sobrescrita. Não desenha automaticamente detalhes dimensionados de cada conexão.
- `audit_delivery`: project, cut_plan e connection_report opcionais; verifica identidade por SHA-256 do JSON canônico, revisão, cobertura da alocação e decisões nos contatos planares. Planos de versões anteriores sem hash precisam ser recalculados. Não valida conteúdo forjado nem substitui testes de geometria/fabricação. Mesmo com todos os critérios verdadeiros, status preliminar.
- O módulo de corte passa a emitir project_sha256. As propostas de conexão não adicionam material à geometria. Toda mudança física requer nova revisão, verificação, regeneração dos produtos e nova auditoria.
Teste: `python adapters/test_connections.py`; exemplo público: `python examples/connections_demo.py pasta_nova`.

## 0.8.2 — Conexões físicas e sarrafos
`model_connections`: recebe `project` livre, `expected_revision`, `cleats` (lista de `{id,parts,origin,size,rationale}`, origem e dimensões XYZ em mm) e opcionalmente `holes` (lista `{part,center:[u,v],diameter,purpose:"clearance"|"test"}`), `available_tools`. Gera uma nova revisão sem alterar a anterior, valida sólidos, contatos de cada sarrafo com os dois painéis e rejeita contatos adicionais não declarados. Sarrafo ortogonal de seção quadrada; dimensão maior é comprimento. Os furos são passantes em perfis planos, não pré-furos cegos ou especificação de parafuso. As demais interfaces devem receber decisões independentes. `plan_cleat_stock`: recebe `model_result`, `stock_lengths` (lista `{id,section_mm,length_mm}`), `kerf`, `end_margin`, `end_allowance`; planeja cortes longitudinais em sarrafos comprados na seção pronta, sem baixar estoque. O plano de chapa misto e o plano linear são alternativas, não compras cumulativas. Para calcular a chapa isolada, usar os brutos de painéis e manter rastreabilidade ao modelo completo; não remover os reforços do CAD final. Não libera fabricação. Teste: `python adapters/test_physical_connections.py`.

## 0.8.2b — Ferragens e furos espaciais
- `model_hardware`: `project`, `expected_revision`, `hardware` (1–50 registros explícitos; projeto livre). Produz nova revisão de madeira e registro associado com origem, geometria, hash e BOM de compra. Coordenadas XYZ globais em mm, eixos unitários. `screw`: id,type,parts (passagem/receptora), entry,axis,first_depth,shaft_diameter,clearance_diameter,pilot_diameter,length,head_diameter,head_height,tip_reserve. Comprimento nominal abaixo da cabeça; cilindro simplificado; engajamento intencional calculado pela diferença de áreas. `dowel`: id,type,parts,seam,axis,diameter,bore_diameter,embed_a,embed_b,extra_depth,tip_reserve. Dois furos cegos. `bracket`: id,type,parts,origin,u,v,leg_u,leg_v,width,thickness. Perfil L extrudado na direção u×v; envelope sem furos de montagem.
- `export_hardware`: `model_result` integral, regenera e compara; exporta subconjunto madeira (STEP, DXF, CSV, JSON, furacoes.json), STEP composto com ferragens e STEP individuais, BOM de compra CSV, PNG/SVG e registro. STEP composto admite sobreposição intencional de rosca registrada. DXF só representa o perfil de extrusão e furos passantes locais antigos; **não** representa furos espaciais `bores`. Consultar furacoes.json para suas coordenadas, eixos, diâmetros e profundidades. Não usar como CNC.
- `export_hardware_guide`: `model_result`; produz PDF didático com cortes esquemáticos, medidas de exemplo, etapas e alertas. Não libera fabricação.
- `audit_delivery`: aceita `hardware_result` e `hardware_required`; quando solicitado ou existirem bores, verifica registro recalculado e identidade da revisão. Para cantoneiras sem bores é obrigatório solicitar a verificação explicitamente. Nunca perder o registro associado ao modificar um projeto; operações posteriores devem reavaliar as ferragens e conexões.
- `plan_cut` recebe apenas o projeto de madeira retornado; ferragens compradas não entram no estoque de chapas. Não reusar plano anterior. Exemplos em `examples/hardware_demo.py` e testes em `adapters/test_hardware.py`. Não modela roscas, pontas, cabeça escareada, furos de cantoneiras, força, tolerâncias ou montagem física. Não inferir pré-furo por diâmetro nominal sem fabricante e material. Nenhum ensaio físico.

## Referências 0.8.2c
Seis operações locais: `plan_reference_search`, `validate_reference`, `compare_reference_solutions`, `catalog_references`, `search_reference_catalog`, `link_reference_decisions`. Consulte `../docs/referencias-0.8.2c.md`. Pesquisa real é executada pelo agente via web, não pela CLI.


## 0.8.2de
Novas operações: review_concepts, link_concept, render_solid. Consulte ../docs/design-visual-0.8.2de.md. Instale requirements-visual.txt da raiz quando possível; render_model permanece alternativa sem VTK.

### export_visual_guide — 0.8.2f
Gera PNG de acabamento principal/posterior, explodido identificado opcional, seção e recorte 3D de união opcionais, fichas por componente e relatório de revisão. Argumentos e exemplo: [visual-0.8.2f.md](../docs/visual-0.8.2f.md). VTK opcional, não altera CAD, sem liberação de fabricação.

## 0.8.3 — manual construtivo
`review_assembly(project, stages, records, available_tools, hardware_result, connection_report, family)` verifica cobertura, revisão e pendências. `export_assembly_manual` adiciona PDF, PNG de etapas, detalhes opcionais e fichas; `root` é fornecido pelo CLI. Consulte `docs/manual-0.8.3.md`. Não libera fabricação.

## Caderno integrado 0.9
Consulte ../docs/caderno-0.9.md para plan_materials, export_fabrication_book e audit_fabrication_book. Para caderno completo, instale requirements-observed.txt e requirements-visual.txt. O PDF é preliminar e o estoque deve ter origem declarada.

## Entrada de projeto detalhado 0.9.1a
Leia `../docs/fluxo-0.9.1a.md`. Execute `python adapters/workflow.py requisicao.json --output-root pasta_nova` com `validate_brief`, `preflight` ou `run_workflow`. Este é o caminho de agente para criar, alterar e exportar caderno com brief e registro de execução. O `project_cli.py` permanece a interface nativa de baixo nível; não confundir chamada declarada com execução.

## 0.9.1b
Leia `docs/construtibilidade-0.9.1b.md`. Novas operações `search_material_catalog`, `propose_connection_methods`, `tolerance_stack`, `select_screw_candidates`, `review_construction`. Revisão protegida via workflow.py; `require_construction` opcional para exportação. Mantém modo preliminar e toda interface anterior.


## 0.9.1c — Estrutura e segurança
Antes de finalizar fabricação, execute `review_technical` via `workflow.py` na revisão CAD e brief confirmados. Verifique densidades e fontes, apoios, cargas de uso e mau uso, caminhos de compressão e flexão quando o modelo analítico couber. Revalide especificações construtivas com as entradas da 0.9.1b. Consulte `docs/estrutura-0.9.1c.md` no motor. Se houver bloqueios, proponha correções concretas e recalcule. `require_technical_screen=true` no fluxo de exportação implica também revisão construtiva; não equivale a liberação. Não use limiares universais de segurança; CPSC playground é benchmark opcional, nunca aprovação de brinquedos. Mantenha M2/M3; não atribua M4–M6 com esta triagem. Não ensaie carga com criança; considerar profissional quando houver carga humana/ocupação. Entregue o relatório de hipóteses, cálculos e bloqueios separado do caderno até 0.9.1d.

## Prioridade 0.9.1d — documentação de construção em duas camadas
Para projeto detalhado use `workflow.py` com `export_builder_documents`, conforme `docs/documentacao-0.9.1d.md`. Reutilize o caderno integrado e gere caderno do construtor, anexo técnico, mapa de furação e moldes A4 selecionados. Não invente dimensões, confirmação, preços, tempo, ferramentas, inspeções ou fixações. Revalide entradas de construção e triagem, mostre bloqueios e ações específicas; M2/M3 não liberam fabricação. Imprimir moldes a 100%, verificar 100 mm horizontal e 50 mm vertical fisicamente; distinguir perfil de seção de bruto, face A espelhada, furação lateral em XYZ. Criança somente em atividades seguras sem ferramentas, com adulto; sem tarefas obrigatórias. Custos/tempos parciais com base declarada. Preservar histórico e dados privados no Drive; no GitHub apenas código e testes.


## 0.9.1e — validação integrada
Quatro casos sintéticos e nove testes de aceitação; auditoria de documentos ampliada. Consulte `docs/validacao-0.9.1e.md`. Não encerrar o ciclo sem teste de host, engenharia resolvida e avaliação humana; 0.9.1e.1 prioriza essas lacunas.
