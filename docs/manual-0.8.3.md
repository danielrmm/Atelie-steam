# 0.8.3 — Manual construtivo por revisão

O módulo `adapters/assembly_manual.py` reutiliza `project_cli.check`, `connections.review_connections`, `hardware.model_hardware`, `render_solid.meshes`, `visual_guide` e os diagramas vetoriais dos guias anteriores. Não altera o projeto CAD. É uma proposta de sequência, não um solucionador de trajetória, resistência ou segurança.

## Contrato

`review_assembly` e `export_assembly_manual` recebem `project`, `stages` (lista ordenada de objetos com `title`, `add` IDs novos, `instruction` e `check`), `records` do contrato review_connections, `available_tools` (nomes canônicos das ferramentas efetivamente disponíveis), `hardware_result` opcional e `connection_report` opcional. `family` ativa a separação de tarefas. Não presumir ferramentas ou ferragens reais. Cada peça aparece uma única vez; nenhuma pode faltar. O relatório de conexões é recalculado; quando fornecido, exige igualdade integral. O registro de ferragens é recalculado e comparado, não apenas identificado pelo hash. A união é apresentada na primeira etapa em que as duas peças e seus reforços declarados estão presentes; isso não prova acesso ou trajetória. A ausência de decisão, reforço, parafuso, ferramentas, bem como os limites das cantoneiras e bores sem registro, gera pendências.

Exemplo de sequência: `[{"title":"Base","add":["A"],"instruction":"Apoiar a base a seco.","check":"Conferir alinhamento."},{"title":"Parede","add":["B"],"instruction":"Apresentar a parede.","check":"Conferir esquadro e acesso."}]` (IDs apenas ilustrativos, usar IDs reais).

Exportação aceita também `details`: lista de `{stage: número, joint: contrato de seção de visual_guide}`. As peças devem estar presentes e pelo menos uma deve ser nova nessa etapa. As linhas de colagem só podem representar método glue declarado ou interfaces do sarrafo declarado. A geometria da seção e o recorte são verificados pelo módulo existente. `include_sheets` (default true) gera fichas de todas as peças. VTK é necessário para a exportação; a revisão textual funciona sem VTK. Não alegar renderização quando indisponível. Execute a CLI com `--output-root` novo, sem sobrescrever exportação existente.

## Produtos

- `manual-construtivo.pdf`: visão geral, preparação, etapas ilustradas, técnicas, fixadores nominais e pendências, inspeção e participação infantil quando aplicável.
- `etapa-NN.png`: duas vistas dos sólidos presentes, cor verde para peças novas, IDs visíveis; listar peças novas ocultas, ferragens externas não desenhadas. Câmeras enquadram cada subconjunto e não mantêm escala fixa.
- `detalhe-NN-secao.png` e, quando solicitado, recorte tridimensional; `ID-perfil.png` e tabelas de coordenadas paginadas, separados do PDF.
- `manual.json`: identidade, etapas, preparação, conexões e hardware, detalhes, fichas e bloqueios.

Furações espaciais são descritas por entrada e eixo global, diâmetro e profundidade. Para parafusos e cavilhas com registro nominal, os diagramas anteriores são reaproveitados. Não inferir fixadores, tolerâncias, torque, acesso, adesivo ou resistência a partir do contato. Os planos de corte, BOM completo, integração dos documentos e referências ficam para o caderno 0.9; consultar/recalcular plano da revisão antes de fabricar. Todos os manuais são preliminares. Teste físico por adulto, verificação de ferramentas e inspeção são indispensáveis. As fichas não são moldes 1:1.

## Testes

`python adapters/test_assembly_manual.py`: cobertura de peças, sequência, relatórios alterados, fixadores ausentes/divergentes, furação sem registro, detalhe inválido, exportação e preservação de revisão. Incluído em `tests/regression.py`.
