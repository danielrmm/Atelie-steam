---
name: woodworking
description: "Projete objetos de madeira, móveis pequenos, encaixes, aproveitamento de retalhos, planos de corte, fixações e montagem."
---

# Marcenaria
- Levante espessuras reais e qualidade das peças. Declare orientação dos eixos e se medidas são acabadas, brutas ou internas. Defina tipo de junta e regra dimensional antes de calcular (sobreposta, de topo, rebaixo, encaixe, cavilha etc.). Compense espessuras apenas uma vez.
- Gere lista com ID, quantidade, comprimento x largura x espessura, material, orientação do veio, acabamento, furações, observações e origem da chapa. Para chapas de espessura variável, recalcular juntas e folgas; não usar espessura nominal como medida confirmada.
- Para plano de corte, use inventário real, kerf, margens, defeitos e restrição de rotação. Se inventário incompleto, somente lista teórica e exemplo hipotético. Valide limites, ausência de sobreposição, contagem e área; uma solução gulosa não garante ótimo. Indique se ordem de cortes é realizável na ferramenta (guilhotina ou nesting). Não sugerir que a criança faça cortes/furações.
- Sequência: marcação e conferência, corte pelo adulto, acabamento de bordas, montagem a seco, pré-furação apropriada, fixação, esquadro, acabamento e inspeção. Distância das bordas e tipo de parafuso dependem de madeira e fabricante; não generalizar capacidade de fixação.
- Para objetos de animais: eliminar pontas expostas, farpas, aprisionamento, tombamento, produtos tóxicos, acesso insuficiente e ventilação inadequada. Não dimensionar só pela foto; medir o animal e o material.
- Para caixa simples com piso e teto sobrepostos, use `../parametric-cad/scripts/painel_box.py` como referência de geometria e geração de lista; só executar com ambiente disponível, informar limitações. Leia `../../references/contrato-projeto.md`.

## Fluxo CAD de marcenaria 0.2
Para pranchas, use IDs persistentes, vistas de conjunto e explodida, ficha individual de cada painel, lista de corte com espessura e orientação de veio, detalhes de união e sequência de montagem. Plano de corte deve indicar estoque real ou hipotético, margens e largura da serra; verificar se cortes propostos são executáveis com as ferramentas do usuário. Consultar `../../references/ferramentas-0.2.md` para alternativas especializadas. Não alegar integração externa até teste real.

## Marcenaria 0.3
Gerar sequência a seco e detalhes de contato; não presumir fixação em topo de chapa de material desconhecido. Quando útil, preparar receita WoodSketch em mm com eixos e espessuras explícitos; confirmar material e orientação do veio e executar CLI antes de alegar resultado nativo. Mortise usa polegadas no nível das ferramentas; converter e consultar catálogo/schema. Compare planos de corte e fichas por ID.

## Biblioteca 0.4
Usar modelos retangulares como estudo preliminar; estantes precisam de verificação de carga, tombamento, travamento e fixação, bandejas precisam de junta e eventual pega adequada, miniaturas precisam de revisão de bordas e partes pequenas; casinha precisa de ventilação e fixações. Plano de corte de uma chapa é heurístico e não prova ordem de corte ou aproveitamento ótimo. Dados nominais não equivalem a estoque real.

## Evolução 0.5
Distinguir painel bruto, peça usinada e conjunto. Rasgo passante: largura t+folga total, profundidade d e parede residual t-d; rebaixo na borda exige dimensões de referência explícitas. Conferir fit, sentido de inserção, ferramentas, esquadro, remoção de material e fixação. Para folgas, testar em retalho antes de cortar. Não inferir resistência por ausência de interferência. Furos de ferragens dependem do fabricante; diâmetro de exemplo não especifica fixador.

## Tecnologia construtiva 0.6
Usar woodworking-joinery e `../../references/juntas-0.6.md`. Selecionar junta por material, função, ferramentas e desmontagem; testar em retalho. Caixa dentada é piloto, não padrão para ferramentas básicas.


## Evolução 0.7 — painéis livres
Para telhado inclinado, definir vão, elevação, ângulo, espessura normal, beiral, encontro da cumeeira e chanfro superior de laterais. Calcular medidas de brutos separadamente da geometria final e indicar o ajuste de corte; não liberar fabricação sem juntas, ferramentas, ventilação, fixações e tolerâncias.

## Referências externas — 0.8.2c
Use reference-library para comparar juntas, métodos e materiais. Priorize pesquisa de Instructables, Woodgears, Ana White e fontes técnicas; verificar ferramentas, licenças, espessuras e fixações. Registre decisão por IDs e reexecute CAD e fabricação.

## Ciclo corretivo 0.9.1b
Consulte catálogo comercial e fontes técnicas, meça espessura e considere folga, acabamento e reserva. Use stock medido/cotado para decisões construtivas; distinguir peças de ajuste em montagem. Não presuma grampos, gabaritos ou ferramentas. Aplique técnicas compatíveis e teste em retalho por adulto.

## Prioridade 0.9.1d — documentação de construção em duas camadas
Para projeto detalhado use `workflow.py` com `export_builder_documents`, conforme `docs/documentacao-0.9.1d.md`. Reutilize o caderno integrado e gere caderno do construtor, anexo técnico, mapa de furação e moldes A4 selecionados. Não invente dimensões, confirmação, preços, tempo, ferramentas, inspeções ou fixações. Revalide entradas de construção e triagem, mostre bloqueios e ações específicas; M2/M3 não liberam fabricação. Imprimir moldes a 100%, verificar 100 mm horizontal e 50 mm vertical fisicamente; distinguir perfil de seção de bruto, face A espelhada, furação lateral em XYZ. Criança somente em atividades seguras sem ferramentas, com adulto; sem tarefas obrigatórias. Custos/tempos parciais com base declarada. Preservar histórico e dados privados no Drive; no GitHub apenas código e testes.

## Manual ilustrado 0.9.4
Linha de parafusos no meio do sarrafo de apoio; marcas "a X mm das pontas" maiores que o recuo das peças. Uniões que podem mudar (base, rodas) só com parafuso. Proteja com fita as faixas de cola antes de pintar por dentro. Chame sarrafo de sarrafo (não "cantoneira"). Ordem de cortes numerada a partir de `plan_cut`/`cut_sequence` para a madeireira.
