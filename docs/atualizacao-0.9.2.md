# 0.9.2 — continuidade, correção e consulta STEP

## Contrato e limites
Requisitos e critérios de aceite: preservar uso entre revisões, detectar contradições, executar motor empacotado, realizar até três alterações explícitas e recalcular, preservar arquivos independentes do visualizador. Acrescentar gabaritos de regiões selecionadas, atividades infantis por tarefa e retomada com manifesto auditável. Testar sem enviar projetos a terceiros nem chamar funções pagas.

Esta versão não implementa um dimensionador estrutural universal nem converte um carrinho em brinquedo aprovado. Ensaios físicos, avaliação por iniciante/marceneiro, impressão calibrada e iPad/Safari real são evidências separadas.

## Entrada estável
Localizar a instalação real de parametric-cad; executar `python /caminho/real/scripts/atelie.py --locate`. O lançador resolve o motor pelo próprio arquivo: pacote `../engine/adapters`, ou checkout canônico. Não pressupor `/mnt/data`, diretório atual nem disponibilidade de GitHub. Preparar venv conforme requirements-observed.txt e requirements-visual.txt do motor localizado. Executar `preflight` antes de modelar; script faltante e dependência faltante são problemas distintos. Sem executor, retomar requisitos/conceito e declarar o impedimento de execução.

As operações abaixo são objetos JSON enviados ao lançador. O fluxo existente e operações legadas continuam disponíveis.

## Registro de requisitos
Criar com `new_requirements(project_id, entries)`. Cada entrada tem id, text, origin (user/assumption/reference), status (active/pending/retired), introduced_revision, basis e bindings. Exemplo sintético:

```json
{"id":"USE","text":"Carroceria conduzida por usuário dentro, pés no chão, sem piso ou assento","origin":"user","status":"active","introduced_revision":1,"basis":"Resposta simulada; substituir pelo registro real","bindings":[{"path":"/fields/use_profile/value/mode","value":"foot_propelled"},{"path":"/fields/use/value/human_load","value":false}]}
```

Vínculos comparam valores estruturados do brief; não interpretam automaticamente todos os textos ou a geometria. Representar também ausência de piso e assento nos vínculos quando essenciais. Conferir CAD e instruções separadamente. Manter IDs e origem. `amend_requirements(registry, expected_version, project_revision, replacements, user_decisions)` exige decisão registrada para alterar/retirar uma entrada do usuário. O histórico guarda before/after. A evidência é declarativa, não autenticação.

Usar `run_workflow(..., requirements=registro, require_requirements=true)`. Em `modify_project`, incluir `previous_requirements` recuperado da revisão anterior; o fluxo exige ancestralidade do registro e recusa substituição silenciosa. No início da sessão, ler os arquivos da última revisão; não prometer memória automática em outro chat.

## Perfil de uso
O campo opcional do brief `fields.use_profile` segue o mesmo envelope status/value/basis. Seu value contém mode (stationary/pushed/foot_propelled/ride_on), user_position (inside/outside/on_top/none), weight_support (ground/structure/none), floor e seat booleanos, secondary_modes (lista) e basis. Para foot_propelled: confirmar usuário dentro, peso no chão, sem piso/assento; use.occupiable=true, human_load=false, anchored=false e classe C. Isso não dispensa cargas de apoio/mau uso, ergonomia ou acesso. Não impor piso/ancoragem fixa para satisfazer uma regra de estrutura estática. Outros usos ocupáveis/escaláveis mantêm a exigência de carga humana.

## Correção executável
`run_corrective_plan` no fluxo protegido recebe brief, initial={project,construction,technical}, attempts, context, alternatives e targets opcionais. Cada tentativa contém changes (mesmo formato de modify_project), construction, technical e rationale. Uma a três tentativas, duas ou três alternativas com id/description/benefit/tradeoff/basis. O motor modifica o CAD e reexecuta review_corrective_cycle; impede mudanças silenciosas de carga, densidade, apoios e casos, ou redução da margem. Não aceitar uma tentativa sem alteração geométrica.

As metas selecionáveis são stability, compression_paths e connection_decisions. Parar quando elas forem atendidas; manter materiais, juntas e ensaios pendentes no resultado. Se não forem, devolver as alternativas e o histórico reprovado. O agente prepara alterações e opções fundamentadas; o motor não inventa uma solução estrutural. Resultados de computação e project_resolved permanecem distintos.

Para perfil móvel, technical.use_cases recebe registros id/method/status/basis/verification. IDs esperados: forward_wheel_stop, turn_lateral, edge_support, front_collision e rear_pull. Status pending/planned/external_evidence são registros de cobertura, não aprovação. O motor estático não executa análise de impacto, dinâmica de curva ou torção. Mostrar lacunas com método/ensaio necessário. Não transformar 80 N ou qualquer medida de um exemplo em regra universal.

## Documentos e impressão
`export_builder_documents` aceita requirements e template_regions. Revalidar requisitos na revisão atual; o caderno mostra finalidade e requisitos ativos, histórico resumido e efeito em massa/margem estática. Anexo mantém hipóteses, aberturas identificadas com medidas e cobertura dos casos móveis. cut_mode=fit_on_assembly leva instrução prática ao caderno. O mapa só declara furos efetivamente modelados.

Selecionar template_ids e, quando útil, template_regions={"P01":[umin,vmin,umax,vmax]}. Cada região é um recorte dentro do perfil, impresso em escala nominal com coordenadas e calibração; não equivale ao molde completo. Usar para curvas/detalhes e deixar retas por cotas. Não selecionar região que omita uma curva necessária. Não há reconhecimento automático de todos os trechos curvos. Conferir cobertura na ficha de cada peça.

Atividade infantil de etapa pode continuar como opção simples legada ou ser objeto com task (measure/mark/hand_sand/apply_glue/paint/sort_parts), age_basis, supervision, material_basis, risk, control e check. É proposta condicionada à avaliação real pelo adulto, nunca autorização automática. Não exigir participação em toda operação; oferecer tarefas úteis onde couber. Corte, furação, ferramentas elétricas e ensaios de carga ficam com adulto.

## Pacote de retomada e visualização
`export_project_package(project,brief,requirements)` gera STEP, dados editáveis, preview.png, abrir-projeto.html, retomar.md e manifesto de tamanhos/hashes, além do ZIP. Incluído automaticamente na exportação de documentos com requirements. `restore_project_session(directory)` audita e devolve os dados; recusa alteração de requisitos conflitante mesmo com hashes atualizados. Hash não é assinatura inviolável contra substituição integral do pacote.

Para STEP já existente, `prepare_step_view(step_file,expected_sha256,expected_bodies)` importa e verifica localmente, copia os bytes originais e gera prévia/HTML. Não reexporta STEP. Não altera o original. Retorna corpo(s), hash e registro external_upload=false/paid_actions=[]. Não é teste do serviço externo.

O HTML mostra prévia embutida sem JavaScript e oferece baixar STEP. WebCAD é link externo opcional, seguido de importação manual pelo usuário. Nenhum upload, IA, simulação ou exportação paga automático; confirmar destino e arquivo específico antes de upload assistido. Salvar projetos de origem separadamente; visualizadores não são arquivo mestre. Não prometer gratuidade permanente. ParCAD fica experimental e fora do fluxo de consulta STEP existente; sua retenção hospedada não substitui os arquivos originais.

## Aceitação
Testes automatizados: histórico por três alterações e serialização; conflito antes do preflight; substituição do registro anterior; tipo booleano; perfil pés no chão; regressão ocupável legado; pacote auditado/reaberto; adulteração com hashes refeitos; cópia STEP byte a byte e contagem de corpos; execução fora do cwd e no pacote instalado; correção real/limite de ciclos/carga preservada; regiões de molde; atividade infantil com contexto; documentos com retomada; casos móveis.

Casos reais adicionais: consulta à Kombi de 46 corpos pode ser preparada localmente; upload externo requer autorização específica. Avaliação humana, impressão e iPad físico não podem ser marcados como executados por testes sintéticos.
