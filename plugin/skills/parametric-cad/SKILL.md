---
name: parametric-cad
description: "Modele peças e conjuntos paramétricos, gere código OpenSCAD, modelos geométricos e arquivos de intercâmbio quando houver motor disponível."
---

# CAD paramétrico
- Defina unidades mm, origem, eixos, parâmetros independentes, fórmulas derivadas e IDs. Use dimensões positivas, espessuras, folgas e tolerâncias explícitas. Separe geometria nominal de operação de usinagem.
- Prefira código OpenSCAD ou Python CAD (CadQuery/build123d) conforme motor realmente disponível. Não declare que executou motor não acessível. Um .scad é fonte editável; STL é malha, não CAD paramétrico; STEP exige exportador sólido verificado. Não mude extensão para simular conversão.
- Gere vistas e BOM da mesma geometria. Valide volumes, caixa envolvente, contagem, interferências não intencionais (contato de faces permitido) e abertura/curso quando aplicável. Verifique sólidos e malha após exportação; descreva o que a verificação não cobre.
- Com OpenSCAD instalado: execute `openscad -o modelo.stl modelo.scad`, capture código de retorno, verifique saída e unidades. Para peças separadas preserve IDs e não una componentes com movimento relativo. Para biblioteca Python, confira importação e versão antes de usar. Sem motor, entregue fonte e desenho derivado com status não renderizado.
- O script `scripts/painel_box.py` produz exemplo determinístico de caixa retangular com porta inferior retangular e teto sobreposto: JSON de parâmetros, BOM CSV, OpenSCAD, SVG e plano de corte ilustrativo. Leia `scripts/README.md` antes de usar; não extrapole para geometrias não suportadas.
- Sempre documente revisão, hipóteses, parâmetros e testes. Não use imagem generativa como desenho cotado ou prova de geometria.

## Roteamento 0.2
- Detectar bibliotecas e binários reais antes de executar. Priorizar CadQuery/OpenCASCADE quando disponível para sólidos BREP, STEP, montagens nomeadas e projeções ocultas/visíveis; ezdxf para contornos e cotas 2D; OpenSCAD como alternativa paramétrica baseada em código. Separar fonte paramétrica de STEP (geometria sólida editável por operações CAD, mas sem histórico paramétrico original) e STL (malha). Não assumir que bibliotecas estarão presentes em toda conversa.
- Para exemplo de caixa nominal, execute `python scripts/pranchas_box.py caminho/parametros.json pasta_saida` a partir da pasta da skill ou use caminhos absolutos. O script reutiliza painel_box.py, gera PDF, STEP, SVG, DXF, CSV e relatório. Escopo limitado a painéis ortogonais e dimensões compatíveis com layout A3; adapte o gerador para outros casos.
- Para soluções externas, leia `../../references/ferramentas-0.2.md`. Priorizar uso gratuito; projetos caseiros podem ser públicos se o usuário autorizar a publicação daquele conteúdo. Não transmitir fotos familiares, credenciais, dados privados ou documentos profissionais a serviços públicos. Não instalar servidores sem autorização e não alegar integração não verificada. MCP local/CLI exige host compatível; WebMCP depende do navegador e da aplicação; MCP remoto precisa de endpoint e autenticação comprovados.

## Roteamento 0.3
Leia `scripts/README-0.3.md` e `../../references/integracoes-0.3.md`. Para caixa ortogonal, `python scripts/export_oficina.py parametros.json saida` gera interface paramétrica autônoma e receita WoodSketch. Verificar compatibilidade de geometria e cruzar resultados com Python. Para outras formas usar motor CAD apropriado. Receita JSON não equivale a arquivo nativo nem prova execução. Quando possível, validar o schema vivo e executar CLI ou chamada MCP autorizada. Não confundir WebMCP de navegador com endpoint remoto.

## Roteamento 0.4
`biblioteca.js` calcula quatro famílias ortogonais: casinha, estante, bandeja e miniatura aberta. `export_biblioteca.py` gera HTML autônomo, PNG/SVG, CSV, fonte SCAD nominal e parâmetros JSON. `export_solid.py` recebe JSON exportado, recalcula a partir dos parâmetros (não confia nas peças serializadas), exporta STEP e verifica sólidos, volume e interseções. Leia `scripts/README-0.4.md`; a interface é projeção esquemática de caixas, não CAD BREP interativo. Preserve os IDs da casinha 0.1–0.3; outros modelos usam IDs próprios. Não extrapole para curvas, engrenagens ou geometrias inclinadas.

## Evolução 0.5
Para juntas de topo, rasgos e rebaixos, painéis com furos e engrenagens externas, consulte scripts/README-0.5.md e execute scripts/componentes.py. Preserve operações e parâmetros; STEP deve ser reimportado e comparado em contagem e volume. DXF de contornos não é usinagem. Para novo tipo de operação, testar com motor CAD real. Engrenagem aproximada não é perfil de produção; reportar amostragem e limites.

## Roteamento 0.6
Usar `scripts/marcenaria.py` e `scripts/detalhes_caixa.py` conforme `scripts/README-0.6.md`; respeitar escopo, verificar STEP e DXF. Separar modelo geométrico, trajetória e teste físico.


## Evolução 0.7 — painéis livres
Usar scripts/paineis_livres.py para perfis poligonais simples extrudados com furos circulares e recortes poligonais passantes, eixos locais ortonormais e posicionamento espacial. Leia scripts/README-0.7.md. Separar espessura física de comprimento de extrusão em seções longitudinais. Não apresentar perfil DXF de seção como contorno de corte de chapa. Validar sólidos, volumes, interferências e reimportação; exportar somente com motor disponível.

## Referências externas — 0.8.2c
Use `engine/adapters/reference_library.py` via CLI conforme documentação. `link_reference_decisions` mantém sidecar e hash/revisão; não altera schema geométrico. Executar CAD, cortes e revisão das conexões com ferramentas existentes.

## Design e visualização 0.8.2de
Use render_solid do motor empacotado (VTK opcional; leia docs/design-visual-0.8.2de.md). Exporta PNG preenchido, GLB em metros Y-up, folha de peças; valide contra CAD. Não substituir STEP por malha, nem fingir ferragens externas incluídas.

## Consolidação visual 0.8.2f
`export_visual_guide` usa o CAD verificado sem editar geometria. Leia `engine/docs/visual-0.8.2f.md` no pacote (checkout: docs/visual-0.8.2f.md). Forneça acabamentos por ID, deslocamentos XYZ explícitos, plano/recorte de detalhe e seleção de fichas; nunca trate textura como especificação física. Preserve export_project, render_model e render_solid. O guia não substitui CAD, DXF, planos de corte e manual executivo.

## Manual construtivo 0.8.3
O motor inclui `review_assembly` e `export_assembly_manual`; leia `engine/docs/manual-0.8.3.md`. Usam os sólidos e relatórios existentes, sem alterar schema. VTK necessário à exportação visual; revisão textual independente. Não inventar render se indisponível.

## Caderno integrado 0.9
Leia `engine/docs/caderno-0.9.md` e acione a CLI com `plan_materials`, `export_fabrication_book`, `audit_fabrication_book`. Preserve funções independentes. VTK e pypdf necessários ao caderno. Se ambiente indisponível, não fingir exportação; declarar fallback e pendências.

## 0.9.1a — execução comprovada (prioridade sobre roteamento anterior)
Para detalhamento, criação/revisão e caderno use `engine/adapters/workflow.py` (stdlib) e o contrato `engine/docs/fluxo-0.9.1a.md`. Valide brief; `run_workflow` lança preflight e CLI nativa, guarda requisições/saídas e retorno. `preflight` independente testa CAD ou caderno. Preserve CLI de baixo nível para operações auxiliares. Não usar fallback como caderno normal. Se indisponível ou interrompido, declarar causa conhecida e modo degradado, sem afirmar execução. Verificar que `workflow-report.json` está em `completed_preliminary`, hash correto e outputs existentes; maturidade M2 é geometria, não segurança.

## Ciclo corretivo 0.9.1b
Leia engine/docs/construtibilidade-0.9.1b.md. Reuse model_connections e model_hardware; execute review_construction pelo workflow.py e revalide após cada revisão. As tolerâncias referenciam blank A/B/T, não XYZ; não alterar automaticamente CAD ou inventar medida real. Preservar JSON de revisão e registros separados.


## 0.9.1c — Estrutura e segurança
Antes de finalizar fabricação, execute `review_technical` via `workflow.py` na revisão CAD e brief confirmados. Verifique densidades e fontes, apoios, cargas de uso e mau uso, caminhos de compressão e flexão quando o modelo analítico couber. Revalide especificações construtivas com as entradas da 0.9.1b. Consulte `engine/docs/estrutura-0.9.1c.md`. Se houver bloqueios, proponha correções concretas e recalcule. `require_technical_screen=true` no fluxo de exportação implica também revisão construtiva; não equivale a liberação. Não use limiares universais de segurança; CPSC playground é benchmark opcional, nunca aprovação de brinquedos. Mantenha M2/M3; não atribua M4–M6 com esta triagem. Não ensaie carga com criança; considerar profissional quando houver carga humana/ocupação. Entregue o relatório de hipóteses, cálculos e bloqueios separado do caderno até 0.9.1d.

## Prioridade 0.9.1d — documentação de construção em duas camadas
Para projeto detalhado use `workflow.py` com `export_builder_documents`, conforme `engine/docs/documentacao-0.9.1d.md`. Reutilize o caderno integrado e gere caderno do construtor, anexo técnico, mapa de furação e moldes A4 selecionados. Não invente dimensões, confirmação, preços, tempo, ferramentas, inspeções ou fixações. Revalide entradas de construção e triagem, mostre bloqueios e ações específicas; M2/M3 não liberam fabricação. Imprimir moldes a 100%, verificar 100 mm horizontal e 50 mm vertical fisicamente; distinguir perfil de seção de bruto, face A espelhada, furação lateral em XYZ. Participação infantil condicionada à avaliação por tarefa, material e supervisão; aplicar a prioridade 0.9.2, sem tarefas obrigatórias. Custos/tempos parciais com base declarada. Preservar histórico e dados privados no Drive; no GitHub apenas código e testes.


## Prioridade 0.9.2 — entrada estável e preservação do projeto
Caminhos relativos a esta skill; regras de host em `../../references/host-agnostico.md`.
Leia `engine/docs/atualizacao-0.9.2.md`. Use o arquivo real `scripts/atelie.py --locate` e preflight; o lançador resolve o motor do próprio pacote, mesmo fora do cwd. Preparar dependências em ambiente isolado; não baixar outro motor para contornar falha silenciosamente. Para novas entregas detalhadas usar requirements e require_requirements=true no run_workflow; em modify_project comparar previous_requirements.
Use run_corrective_plan para executar alterações explícitas e repetir análises, até três ciclos; não reduzir cargas/metas. Use export_project_package/restore_project_session para continuidade; export_builder_documents com requirements já inclui o pacote de retomada.
Para STEP existente, prepare_step_view copia o original byte a byte, importa localmente e gera PNG e abrir-projeto.html sem rede. Não substituir por modelagem WebCAD/ParCAD. A importação no site é manual e opcional; upload assistido só para arquivo e destino autorizados. Não acionar recursos pagos automaticamente, não prometer retenção do serviço e não usar projetos hospedados como única cópia.


## Prioridade 0.9.3 — entrega direta no iPad
Leia `../../references/entrega-ipad.md`. Apresente primeiro prévias PNG diretamente na conversa, PDFs individuais e STEP original em link separado. ZIP é complemento para arquivamento e compartilhamento; nunca pré-requisito para consultar, revisar ou acessar o STEP. Se só houver ZIP, extraia os produtos relevantes e entregue-os individualmente. Não pedir ao usuário do iPad para descompactar quando o agente pode disponibilizar os arquivos. HTML com dependências ou links relativos não substitui essa entrega direta. Não prometer STEP interativo na conversa ou modelo já carregado no site sem teste específico.
