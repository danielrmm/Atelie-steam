# Roteiro de transição
| Etapa | Entrega | Aceitação |
|---|---|---|
| 0.7.1 | Recuperação e inventário | 57 arquivos e 11 skills recuperados; regressões executadas; backup privado |
| 0.7.2 | Repositório e Drive | repositório criado e autorizado, código revisado e importado; pastas privadas |
| 0.7.3 | CI e Codex | execução reproduzível em runner; logs e PR de teste |
| 0.7.4 | Oficina web | endereço Pages validado no Safari; prévia estática |
| 0.7.5 | Contrato de operações | schema versionado, operações CRUD, validação e exportação |
| 0.7.6 | Integração de agente | MCP/API testado em ChatGPT, ou fallback de execução Python documentado; criação e revisão de projeto de ponta a ponta |
| 0.8 | Fabricação | estoque, kerf, margens, restrição de rotação, sobras e alternativas dimensionais |
| 0.8.1 | Conexões e integridade da revisão | localizar contatos planares; registrar propostas; verificar plano de corte e identidade da revisão; guia didático |
| 0.8.2 | Conexões no CAD — incremento inicial | sarrafos e furos passantes, BOM e plano linear; fixadores, furos cegos e trajetória permanecem pendentes |
| 0.8.2b | Ferragens e furação | furos espaciais, envelopes de parafuso/cavilha/cantoneira, compra separada, guias e auditoria; catálogo e ensaio pendentes |
| 0.8.3 | Documentação de fabricação | fichas individuais, cotas, plano de corte legível e sequência de montagem ilustrada |
| 0.9 | Caderno consolidado | automatizar todos os produtos; revisão cruzada, visual e de conteúdo |
| 0.9.1 | Visualização realista fiel | render derivado da geometria; não substituir o CAD por conceito |
| Posterior a 1.0 | Interação | visualizador manipulável e moldes 1:1 |
| 1.0 | Consolidação | teste de projetos reais e fluxo conversacional completo |

Não confundir Pages com servidor de CAD. Priorizar operações leves locais no navegador e comparar motores remotos ou WASM antes de contratar infraestrutura. Nenhuma publicação ou licença aprovada neste estágio.

### Incremento transversal 0.8.2c
Biblioteca de referências: pesquisa PT/EN, análise, comparação e adaptação rastreável, catálogo privado. Mantém 0.8.3 como documentação construtiva; expansão de domínios, Sheets e busca semântica posteriores.


## 0.8.2de
Incremento 0.8.2de: concepção e renderização sólida VTK + GLB, mantendo 0.8.2c. Próximo 0.8.2f: comunicação visual, explodido identificado, detalhes; 0.8.3 fichas e manual, 0.9 caderno.

### Consolidação visual 0.8.2f
Generalização das amostras: conceito completo, acabamento ilustrativo, chamadas ancoradas e setas de retorno nominal, seção CAD e recorte 3D, fichas iniciais com coordenadas. Próxima 0.8.3: cotas e furações detalhadas, montagem por etapas com conexões e ferramentas; 0.9 caderno integrado. Fotorrealismo avançado depois.

### 0.8.3 — manual por etapas
Implementação inicial do manual com sequência explícita, preparação, imagens CAD, técnicas e fichas, relatórios de conexões e ferragens revalidados. Próxima 0.9: caderno de fabricação integrado, planos de corte, BOM de chapas/sarrafos/ferragens, referências, revisão cruzada e experiência de consulta. Ensaios físicos e host/iPad permanecem pendentes.

## 0.9 — Caderno integrado
Implementado: planos por tipo de material, PDF navegável, fichas paisagem, auditoria e manifesto. Próximo: teste de projeto novo, melhoria de paginação e cotas, inventário Sheets, empacotamento reproduzível e teste do host. Fotorrealismo e mecânica não são prioridades.

## Ciclo corretivo 0.9.1 — construtibilidade (prioridade sobre roteiro anterior)
- 0.9.1a: porta de entrada e execução verificável, classe/envelope, requisitos, maturidade inicial e diferenças de revisão.
- 0.9.1b: decisões de engenharia de uniões, tolerâncias, materiais e catálogo comercial.
- 0.9.1c: estrutura, estabilidade, mau uso previsível e riscos por classe; critérios rastreáveis.
- 0.9.1d: caderno do construtor e anexo técnico, moldes A4, mapas de furação, tarefas, custo/prazo e histórico.
- 0.9.1e: testes completos de objetos distintos e avaliação humana.
- 0.9.2 e 0.9.3: inventário, integração e empacotamento após correções; 1.0 após validação prática.

### Ciclo corretivo 0.9.1
- 0.9.1a: requisitos, classe, preflight e registros de execução (implementado).
- 0.9.1b: catálogo inicial, triagem de comprimentos, verificação construtiva e tolerâncias vinculadas ao CAD (implementação inicial; ferragens e apoios ainda exigem validação específica).
- 0.9.1c: caminho de cargas, estabilidade, estrutura e critérios de segurança contextualizados.
- 0.9.1d: caderno do construtor e anexo técnico, moldes A4 e mapa de furação, compras, custo e tempo, histórico.
- 0.9.1e: testes integrados e validação humana dos achados, antes de 0.9.2 e 1.0.

### 0.9.1c — Triagem estrutural e segurança (implementação inicial)
Massa/centro de gravidade, equilíbrio estático, caminhos de compressão, flexão de prisma, riscos e aberturas, revisão técnica vinculada ao fluxo. Não constitui dimensionamento completo. Próxima 0.9.1d: documentação em duas camadas, moldes A4/1:1, mapas de furação, compras, tarefas, custos/prazo e histórico; depois 0.9.1e: validação integral, inclusive limitações da engenharia estrutural, e teste direto no host.

### 0.9.1d — documentação em duas camadas
Implementação inicial: caderno do construtor, anexo técnico, moldes A4, mapa de furação, compras/tempo e histórico. Próxima 0.9.1e: validação integral dos 17 achados, quatro classes/casos previstos, testes humanos e correções.


## 0.9.1e — validação integrada
Quatro casos sintéticos e nove testes de aceitação; auditoria de documentos ampliada. Consulte `docs/validacao-0.9.1e.md`. Não encerrar o ciclo sem teste de host, engenharia resolvida e avaliação humana; 0.9.1e.1 prioriza essas lacunas.


## 0.9.1e.1 — ciclo corretivo demonstrável
Revisão nativa de duas revisões consecutivas, com base de cargas preservada, valores antes/depois e pendências separadas da verificação física. Demonstração de miniatura sintética com teto reposicionado, quatro contatos decididos e materiais/ensaios ainda pendentes. Documentação com contexto de evidência, comparativo incorporado e rodapé único. Empacotamento a partir do código canônico e teste no layout instalado. Não conclui a validação prática nem libera fabricação.

### 0.9.2
Continuidade e consulta conforme docs/atualizacao-0.9.2.md. Manter como pendências de aceitação o uso no iPad físico, avaliação por iniciante/marceneiro e ensaios apropriados. Biblioteca de métodos dinâmicos/torção e dimensionamento construtivo além do domínio atual continuam dependentes de método e evidência específicos; não declarar 1.0 pela quantidade de testes.

## 0.9.4 — entrega construível para iniciante (implementada)
Instruções consolidadas e agnósticas de host; entrada de dados com ferramentas canônicas, chapa e propostas
do agente; estabilidade nos quatro sentidos com componentes e atrito; alertas de topo fino e corte na
montagem; caderno com pendências por momento, passos de corte, traçagem e gabaritos; anexo legível; trilha
STEAM. Ver `docs/atualizacao-0.9.4.md`.

Próximo (0.9.5): sarrafos gerados automaticamente para contatos de topo fino e predefinição de uniões até M3;
trilha STEAM com referência curricular e avaliação do autor; teste do caderno com um iniciante e no iPad.

## Reorientação (dez/2026) — qualquer projeto, da ideia à execução
O plugin deixa de priorizar só marcenaria. A ordem passa a ser: validar e corrigir a elaboração antes de
novas funções, com referências externas para não sobreajustar.
- 0.9.5: prioridade atualizada no AGENTS.md; integração do branch 0.9.4.
- 0.9.6: banco de avaliação da elaboração — ideias variadas conduzidas por assistente sem contexto, só com
  as skills, e pontuadas por avaliador independente (`docs/avaliacao/`).
- 0.9.7: correção das falhas recorrentes; nova rodada com as mesmas ideias e duas inéditas.
- 0.9.8: comparação com projetos publicados e construídos por terceiros (Instructables, Manual Maker).
- Depois: projeto real, diário de execução e cálculos por área conforme o uso pedir. Os itens 0.9.5
  anteriores (sarrafos automáticos, BNCC, iPad) entram quando a avaliação os indicar.
