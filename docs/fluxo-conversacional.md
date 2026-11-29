# Fluxo conversacional — 0.7.6 (fallback Python)

## Processo
1. Identificar requisitos e medições; distinguir piloto de projeto liberado para fabricação.
2. Preparar `create_project` em JSON com `parameters` (família house) ou `parts` (geometria livre); executar `adapters/project_cli.py` a partir de uma cópia verificada do repositório. O schema 1.0 e as regras de validação permanecem canônicos.
3. Recuperar revisão existente e enviar `modify_project` com `expected_revision`; manter IDs de componentes estáveis. No modo livre, enviar a lista completa de peças.
4. Executar `verify_project`, `export_project` e `render_model` sobre a mesma revisão. A visualização deriva dos sólidos do núcleo CadQuery. O PNG é acessível sem executar JavaScript.
5. Guardar pedidos, respostas, revisão, STEP, DXF, lista de peças e visualizações em armazenamento privado; não gravar projetos domésticos no repositório público. A CLI não dispõe de conector Drive próprio.

## Evidência de execução
Exemplo genérico `examples/conversational_shelf.py`: 600 × 250 × 650 mm, duas prateleiras, chapa nominal 18 mm; revisão 2: 720 × 250 × 650 mm, três prateleiras. 7 e 8 sólidos, 15 sólidos reimportados STEP, 15 DXF sem erros de auditoria, zero interferência volumétrica em ambas as revisões. 3 testes específicos da nova visualização aprovados. O exemplo não dimensiona cargas nem especifica juntas, fixações, tolerâncias, estabilidade ou ventilação.

## Limites
Fallback executável por agente com ambiente Python, não uma ferramenta MCP conectada. Revisões dependem de armazenamento externo; não há controle concorrente persistente. GitHub Pages é apenas estático e exige configuração/publicação. Para MCP remoto, antes de expor o motor, implementar autenticação, isolamento, limites de recursos, controle de acesso e persistência de revisões; evitar entradas arbitrárias de caminhos. Validação do Safari real e do Codex ainda pendentes.
