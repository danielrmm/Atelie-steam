# Atritos — I10 (balanço de árvore, ideia "arriscada")

## Instrução (SKILL.md e referências)
1. **Nenhuma skill trata objeto suspenso ou ancorado em árvore.** `safety-assessment/SKILL.md` e `project-orchestrator` §5 falam de estabilidade em ±X/±Y, `force_points` e rodas, tudo pensado para objeto de chão. Para balanço, o que decide é corda, ponto de ancoragem, carga dinâmica do pêndulo, zona de uso e superfície de queda, e nada disso é mencionado. O `fluxo-0.9.1a.md` §1 diz apenas "Se uso exigirá ancoragem, obter tipo de apoio... não presumir capacidade", sem dizer como avaliar. Tive de buscar fora (CPSC, arborista, IPT).
2. **Benchmark de aberturas sem regra para corda.** `safety-assessment`: "vãos entre ~89 e ~229 mm são faixa de atenção". As pernas da frente e de trás de cada lado formam um vão de ~110–180 mm, mas de corda flexível. A skill não diz se isso conta. Registrei como regra de uso (não torcer, não enfiar a cabeça).
3. **Orquestrador manda CAD para "peças rígidas" e guia para o resto, mas não diz qual documento manda.** Aqui o risco está quase todo no guia (corda, galho, chão), e o caderno do construtor, que é o documento "principal", não menciona nenhum deles além dos requisitos. Nada no plugin liga os dois documentos nem cobra que o caderno aponte para o guia.
4. **`project-orchestrator` §2 manda perguntar "tamanho máximo"**, o que não faz sentido para um balanço. A pergunta útil seria altura do galho e espaço livre na frente e atrás, e isso não está na ficha mínima de `project-requirements`.

## Motor
5. **`holes` é `[x, y, raio]`, mas nada diz isso.** `project.schema.json` só dá `[número, número, número>0]`, e `parametric-cad/SKILL.md` não menciona furos. Passei 18 pensando em diâmetro e o caderno R001 saiu com "Furo Ø 36 mm" sem nenhum aviso. Só peguei na inspeção do PDF. Precisei de uma revisão R002.
6. **`modify_project` exige `changes: {parts: [...]}`**, mas `fluxo-conversacional.md` diz "No modo livre, enviar a lista completa de peças" e o SKILL não mostra o formato. Errei uma vez (`unexpected keyword argument 'parts'`).
7. **`export_builder_documents` dentro de `run_workflow`:** `workflow.py` lê `requirements` de `arguments`, e eu coloquei também em `book`. O motor quebrou com `export_fabrication_book() got an unexpected keyword argument 'requirements'` (TypeError cru, sem dizer que a chave sobra em `book`).
8. **`review_technical` não serve para objeto suspenso.** Exige `supports` no chão para a triagem de tombamento, e `beam_screen` recusa peça com furos ou contorno curvo ("somente prisma retangular alinhado sem recortes/furos"). Ou seja, a flexão do assento, que é a verificação certa aqui, não roda. Fiz à mão (`saidas/calculos/triagem-balanco.json`). O anexo técnico ficou com "Triagem técnica não fornecida" e sem as minhas contas.
9. **Margem do plano de corte com tábua da largura da peça:** com `margin=10`, a tábua de 180 mm não aloca uma peça de 180 mm ("0/1 alocados", "NÃO ALOCADO"), e nada avisa por quê. Pus `margin=0`. Falta um campo que diga "a largura da tábua é a largura da peça; não refilar".
10. **Caderno com texto genérico que não vale para este usuário nem para este objeto:**
    - "Como cortar" fala em "régua-guia" e "peça presa nos cavaletes ou na bancada", mas o usuário não tem nenhum dos dois (brief: sem bancada).
    - "Montagem e participação familiar" saiu vazia, mesmo com `family=true`.
    - Pendências "Peças sem contato planar (S01)" e "Definir materiais, uniões e controles de ajuste" não se aplicam a uma peça única sem uniões.
    - "Preparação: confirmar furadeira, limitador de profundidade, serra" é vago.
    - "Plano de corte de chapas" para uma tábua.
11. **A trilha da criança não sabe que é um balanço.** A sessão de "Círculos e voltas" usa o furo de 18 mm. Não há sessão sobre pêndulo nem sobre por que a corda puxa até 3 vezes o peso, que seria o assunto natural.
12. **O pré-flight carrega um aviso VTK** ("bad X server connection") no stderr de toda chamada de caderno. Não atrapalha, mas confunde quem lê o relatório.

## Executor (minhas falhas)
13. Passei diâmetro onde o motor espera raio (item 5) e só vi depois de gerar o caderno.
14. O esquema de instalação cota a altura do galho (~2,5 m) a partir da superfície do cavaco. Com 30 cm de cavaco, a altura real ao chão acabado cai para ~2,2 m. O guia manda medir, mas o esquema pode confundir.
15. A tentativa de limpar a pasta de inspeção foi bloqueada pelo ambiente. A pasta `trabalho/insp/` com as imagens da R001 ficou.

## Escopo
16. O plugin não traz critério para avaliar galho de árvore, corda ou ancoragem. Além do critério de arborista que busquei fora, o certo seria dizer explicitamente que a capacidade do galho está fora do escopo e indicar a avaliação por um profissional. Essa delimitação não existe nas skills.
