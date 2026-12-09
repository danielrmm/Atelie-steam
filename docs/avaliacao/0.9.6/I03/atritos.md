# Atritos — I03 (caixa com rodízios sob a cama)

1. **Rodízios comprados não podem ser modelados.** `project_cli.check_components` recusa componente fora da caixa envolvente das peças ("componente fora do envelope das peças"). Rodízio sob o fundo está sempre abaixo da madeira. Já o orchestrator (passo 4: "Peças compradas (rodas…) entram em `components` com massa") e a 0.9.4 ("Rodas = componentes wheel") mandam modelar. Consequências:
   - prévias e caderno sem rodas;
   - altura do CAD 140 mm em vez de 200;
   - polígono de apoio = fundo inteiro, maior que o real (rodízios recuados);
   - centro de massa "34 mm do chão" medido do plano do fundo;
   - massa sem rodízios.

   Para não forçar o motor, deixei os rodízios fora do CAD e escrevi isso na entrega.
2. **Rodízio giratório não gera rolagem.** `structural_checks` só preenche `rolling_axes` com peças redondas de madeira (`round_contacts`); componente `wheel` entra na lista `wheels`, mas não marca sentido de rolagem. Rodízio giratório rola em ±X e ±Y, e a triagem trata todos os sentidos como de tombamento.
3. **Lista da madeireira contradiz `fit_on_assembly`** (S03/S04): a folha de traçagem diz "cortar depois de montar", mas a lista de cortes manda cortar a 536 mm. A reserva `allowance_mm` de `materials` não passa para `cut_settings`. Além disso, `propose_connection_methods` marca T01/T02 (laterais de caixa) como `fit_on_assembly`, embora sejam elas que definem o vão. Faltou instrução para esse caso (registrado como corte fixo com justificativa).
4. **Contrato de `review_construction` só se descobre por erro:**
   - o material precisa ser igual ao `material` do catálogo (`compensado`, não "compensado multilaminado de pinus"); a mensagem "material de catálogo incompatível" não diz o valor esperado;
   - colagem simples exige `reinforcements: []`, mas construtibilidade-0.9.1b lista essa chave só para "colagem e sarrafo", e o erro ("especificar adesivo, preparação…") não aponta a chave que falta.
5. **`export_builder_documents` exige que `book.records` repita exatamente o `legacy_connection_report`** (parts, method, rationale, reinforcements). Nenhum SKILL.md ou doc lido explica isso. O erro "conexões do caderno divergem" obrigou a ler `builder_documents._consistent`.
6. **Veio de sarrafo curto:** com `grain='a'` os sarrafos de canto (bruto 20 × 128 × 20) não foram alocados na barra. O caderno saiu com "9/13 componentes alocados" e status `completed_preliminary`, sem falha. Nada orienta a escolha de `grain` a/b para sarrafos.
7. **`validate_brief` lista `sheet` em `optional_pending` mesmo com `stock` resolvido.** Dá a impressão de pendência que não existe.
8. **`confirm_requirements`:** depois da promoção, `baseline` continua mostrando `origin: proposal`, e a promoção só aparece em `events`. Para conferir o estado atual é preciso usar `current_requirements`.
9. **Ponto de força e plano de apoio:** `force_points.height_mm` é "acima do apoio", mas aqui o apoio do modelo (fundo) fica 60 mm acima do chão real. Usei alturas reais (170/200 mm) e anotei a base. Sem orientação para objetos sobre rodízios/pés comprados.
10. **Molde:** a peça com recorte curvo (L01, 900 mm) vira molde da frente inteira em 6 A4. A skill fala de `template_regions`, mas o orchestrator não sugere usar região para recortes pequenos em peças retas grandes.
11. **Abertura do puxador:** a triagem marca 130 × 32 mm como "faixa de atenção 89–229 mm" por uma única dimensão, sem distinguir rasgo estreito de vão onde passa cabeça.
12. **Sem caminho para "parafuso pela face no sarrafo" sem `model_hardware`.** Para declarar parafuso é preciso modelar cada um em XYZ. Ficou como colagem com "parafuso a especificar"; o manual mostra "0 ferragens nominais", embora o usuário vá parafusar.
13. **Ordem de leitura:** o orchestrator manda usar `run_workflow` para criar, mas `propose_connection_methods`, `render_solid` e `search_material_catalog` só existem no `project_cli.py` de baixo nível, que o parametric-cad diz ser "para exploração". Não fica claro se isso é aceitável no fluxo protegido (usei mesmo assim).
