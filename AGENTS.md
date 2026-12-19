# Diretrizes de desenvolvimento
- ChatGPT é a interface principal para solicitar projetos. A oficina web é visualização/edição complementar, não condição para projetar.
- Usar mm, IDs persistentes e JSON de projeto como fonte única para geometria, BOM, desenhos e fabricação. Preservar histórico e distinguir revisão do projeto da versão do software.
- Priorizar marcenaria até 1.0; preservar mecânica sem novas funções. Priorizar iPad, custo adicional zero, tecnologias gratuitas/open source.
- Evitar duplicação de motores e refatorações destrutivas. Antes de modificar, registrar requisito e teste de aceitação; após modificar, executar regressões e inspecionar visualizações. Não declarar resultados não executados.
- Nunca confundir interferência volumétrica zero com resistência ou segurança. Projetos com crianças exigem atividades e riscos separados; peças cortadas e ferramentas perigosas são operadas por adultos.
- GitHub é fonte canônica do código após migração; Drive pessoal armazena projetos e produtos, sem sincronização automática até validação. Não incluir dados pessoais no repositório público. Não assumir disponibilidade de MCP externo nem licença de terceiros.
- HTML deve mostrar prévia estática sem JS; exportar PNG independente. Testar em tablet e distinguir Chromium headless de Safari/iPad real.
- Não criar novo plugin para cada mudança; atualizar o existente apenas quando necessário. O arquivo de manifesto do plugin não é a versão do aplicativo.

## Lições de uso — documentação e fabricação
- Cada revisão precisa regenerar/verificar o plano de corte e a análise de conexões. Use o hash do projeto e `audit_delivery`; não confundir cobertura de documentos com aprovação.
- As conexões devem ter IDs de peças, decisão explícita, método, superfícies, acessórios, ferramentas, etapas, desenho didático, riscos e pendências. Reforços e ferragens não modelados devem ser marcados e incluídos no CAD/BOM/plano antes da fabricação.
- Priorizar instruções para iniciantes, com desenhos originais incorporados ao PDF, quatro representações (realista fiel, técnica, explodida, cotada) e fichas individuais. Não usar imagens ilustrativas como prova CAD. Não presumir equipamentos nem comprar ferramentas sem justificativa.
- Entregar produtos de consulta em PDF/PNG, links no Drive e arquivos computacionais em pasta separada. Visualizador interativo e moldes 1:1 são posteriores. O caderno deve separar tarefas do adulto e da criança.
- Em 0.8.2, `model_connections` incorpora sarrafos ortogonais como sólidos, em nova revisão, com validação dos contatos. Use `plan_cleat_stock` para peças compradas na seção pronta, além do planejamento de chapas. Recalcule todas as saídas; não confunda furos passantes com pré-furos dimensionados ou contato com resistência. Não declare parafusos modelados quando não houver geometria de ferragem.
- Em 0.8.2b, `model_hardware` usa registro explícito de ferragens comprado separadamente, com furos espaciais efetivos no projeto de madeira. Preservar o registro associado e hash; usar `audit_delivery(hardware_required=True, hardware_result=...)` quando houver ferragens, inclusive cantoneiras sem furação. Envelope nominal de parafuso admite apenas engajamento de rosca intencional registrado, não resistência. Não usar valores demonstrativos como especificação real; confirmar catálogo, material, cabeça, ponta, pré-furo, acesso e ensaio em retalho. Grampos ainda não confirmados; nunca sugerir segurar a peça com a mão na furação.

- 0.9.4 (manual ilustrado): o número escrito no passo é o número marcado na imagem; parafusos contados das vistas, com ponta verificada dentro da madeira. Comparar alturas do projeto com a estatura real da criança antes de propor posições (ajoelhada dentro pode não caber). Nada rígido na altura da cabeça de quem brinca do lado de fora. Faixas de cola protegidas antes da pintura interna. Nomes de peça sem ambiguidade comercial. Medir espessura real da chapa e derivar dela as medidas dependentes.

## Referências 0.8.2c
- Use reference-library e docs/referencias-0.8.2c.md; pesquisa nativa PT/EN, nível de acesso e origem por afirmação, segurança independente, catálogo privado seletivo, sidecar vinculado à revisão; nenhuma API ou scraper novo.


## 0.8.2de
Use product-concept-design antes do CAD quando forma/identidade forem relevantes. VTK opcional em render_solid; fallback render_model, sem falsa alegação. Preserve rastreabilidade e revisão; imagens conceituais separadas.

## 0.8.2f
Priorizar conceitos completos, acabamento simulado e guia visual por revisão; `export_visual_guide` usa CAD e não aprova montagem. Separar dados pessoais, manter fallback HLR e revisar imagens.

## Manual construtivo 0.8.3
Para fabricação, defina explicitamente etapas, IDs novos, instrução e conferência. Use review_assembly e export_assembly_manual; não deduza trajetórias nem invente fixações. Recalcule contatos e ferragens, mostre pendências, ferramentas ausentes e tarefas familiares. Entregue manual PDF, imagens e fichas separadas; plano de corte da mesma revisão continua obrigatório.

## 0.9 — Entrega integrada
Para projeto destinado à fabricação, use export_fabrication_book com sequência e materiais explícitos; audite identidade e integridade, não confunda documentação íntegra com autorização de fabricar. Preserve dados pessoais no Drive, não no repositório.

## 0.9.1a — fluxo corretivo
Para projeto detalhado, use `adapters/workflow.py` com brief confirmado e `run_workflow` para criar, alterar e exportar caderno; veja `docs/fluxo-0.9.1a.md`. Operações de baixo nível continuam para exploração/testes. Reutilize dados, confirme classe/envelope e casos de uso, não invente ferramentas ou confirmação. Registre execução nativa ou falha/mode degradado na capa e resposta; não substitua silenciosamente. Maturidade M0–M2 não aprova fabricação. Guarde brief, relatório e histórico de revisão no Drive; não no GitHub.

## 0.9.1b — Engenharia construtiva
Use `construction_design` após M2. Pesquise materiais e técnicas, compare candidatos, defina funções de cada interface, dados reais ou pendências específicas, referências comerciais e parâmetros de instalação. Não chamar um envelope de ferragem de fixação especificada. Vincule tolerâncias ao bruto CAD e ao processo, não aceite cálculo irrelevante. Reavalie após alteração de revisão. No fluxo protegido, `review_construction` registra M3 apenas para completude declarativa; `require_construction=true` para entrega que exige especificações, nunca liberação. Preserve caderno preliminar para estudo explicitamente rotulado; registros do anexo técnico ainda separados. Não publicar dados pessoais.


## 0.9.1c — Estrutura e segurança
Antes de finalizar fabricação, execute `review_technical` via `workflow.py` na revisão CAD e brief confirmados. Verifique densidades e fontes, apoios, cargas de uso e mau uso, caminhos de compressão e flexão quando o modelo analítico couber. Revalide especificações construtivas com as entradas da 0.9.1b. Consulte `docs/estrutura-0.9.1c.md` no motor. Se houver bloqueios, proponha correções concretas e recalcule. `require_technical_screen=true` no fluxo de exportação implica também revisão construtiva; não equivale a liberação. Não use limiares universais de segurança; CPSC playground é benchmark opcional, nunca aprovação de brinquedos. Mantenha M2/M3; não atribua M4–M6 com esta triagem. Não ensaie carga com criança; considerar profissional quando houver carga humana/ocupação. Entregue o relatório de hipóteses, cálculos e bloqueios separado do caderno até 0.9.1d.

## Prioridade 0.9.1d — documentação de construção em duas camadas
Para projeto detalhado use `workflow.py` com `export_builder_documents`, conforme `docs/documentacao-0.9.1d.md`. Reutilize o caderno integrado e gere caderno do construtor, anexo técnico, mapa de furação e moldes A4 selecionados. Não invente dimensões, confirmação, preços, tempo, ferramentas, inspeções ou fixações. Revalide entradas de construção e triagem, mostre bloqueios e ações específicas; M2/M3 não liberam fabricação. Imprimir moldes a 100%, verificar 100 mm horizontal e 50 mm vertical fisicamente; distinguir perfil de seção de bruto, face A espelhada, furação lateral em XYZ. Criança somente em atividades seguras sem ferramentas, com adulto; sem tarefas obrigatórias. Custos/tempos parciais com base declarada. Preservar histórico e dados privados no Drive; no GitHub apenas código e testes.


## 0.9.1e — validação integrada
Quatro casos sintéticos e nove testes de aceitação; auditoria de documentos ampliada. Consulte `docs/validacao-0.9.1e.md`. Não encerrar o ciclo sem teste de host, engenharia resolvida e avaliação humana; 0.9.1e.1 prioriza essas lacunas.


## 0.9.1e.1 — ciclo corretivo demonstrável
Revisão nativa de duas revisões consecutivas, com base de cargas preservada, valores antes/depois e pendências separadas da verificação física. Demonstração de miniatura sintética com teto reposicionado, quatro contatos decididos e materiais/ensaios ainda pendentes. Documentação com contexto de evidência, comparativo incorporado e rodapé único. Empacotamento a partir do código canônico e teste no layout instalado. Não conclui a validação prática nem libera fabricação.

## 0.9.2
Aplicar docs/atualizacao-0.9.2.md: registro de requisitos com ancestralidade, lançador empacotado, modos de uso explícitos, correções CAD e recálculo, consulta STEP sem upload/pagamento implícitos, pacote independente de retomada. Participação infantil avaliada por tarefa/material/supervisão; corte/furação/ferramentas elétricas e ensaios com adulto. Não promover validação computacional a ensaio físico.
