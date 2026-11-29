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
