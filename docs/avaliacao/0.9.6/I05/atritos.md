# Atritos — I05 (reparo: porta de armário com dobradiça de caneco)

1. **Não há conhecimento de domínio para reparo.** `project-orchestrator/SKILL.md` §1 e
   `documentacao-passo-a-passo.md` incluem "reparo da casa" no escopo, mas nenhuma skill nem referência fala
   de ferragens: dobradiça de caneco, regulagem, furo espanado em MDF. Um `grep` por "dobradiça" e
   "caneco" no pacote não acha nada. Todo o conteúdo técnico veio do conhecimento do executor e de uma busca
   na web (catálogo Salice). Para reparos, o plugin só oferece o formato. Sugestão: uma referência curta de
   reparos comuns (dobradiças, corrediças, furo espanado) ou uma regra explícita de buscar fonte de
   fabricante.

2. **Conflito entre "pergunta simples, resposta simples" e o fluxo do guia.** `project-orchestrator/SKILL.md`
   abre com "Pergunta simples recebe resposta simples; não imponha o fluxo inteiro", mas o §1 manda reparo
   para `export_step_guide`, e o §6 pede inspeção das páginas e design-review antes de entregar. Não fica
   claro quando um reparo de cinco minutos merece PDF. Resolvi oferecendo duas opções (texto ou guia) e
   recomendando o guia, mas o critério não está escrito.

3. **`validate_guide` cobra imagem em todo passo, mesmo quando ela só se repete.** `step_guide.py` avisa
   "sem imagem" em cada passo sem `images`. `documentacao-passo-a-passo.md` diz "Sem foto ainda, usar uma
   vista do projeto". Num reparo sem CAD não há "vista do projeto": o executor precisa desenhar os
   esquemas (fiz com matplotlib, fora do motor) e repetir a mesma imagem em vários passos para zerar os
   avisos. Resultado: 9 páginas para 10 passos curtos. Falta orientação para reparos sem foto: aceitar uma
   imagem por grupo de passos, ou ter um campo "fotografar aqui" que não gere aviso.

4. **Nenhuma ferramenta do motor gera esquema para guia sem CAD.** O motor exige imagens prontas
   (`base_dir`), mas não há utilitário para um esquema simples (vista frontal, ferragem rotulada). Cada
   executor vai improvisar o seu.

5. **`validate_guide` não confere `cover_image`.** Ele valida a existência de `images` e de `diagram`, mas
   não de `cover_image` (`step_guide.py`, `validate_guide`). Uma capa ausente só falharia no
   `export_step_guide`.

6. **Reexportar exige apagar a pasta à mão.** `export_step_guide` recusa com "guia já exportado nesta
   pasta". Não há versão nem revisão no guia (`guia.json` não guarda número de revisão), embora o orquestrador
   §7 diga que ajustes "voltam como nova revisão do projeto ou do guia; o que mudou fica registrado".
   Apaguei as versões v1 e v2; o histórico ficou só em `execucao.md` e nas folhas de contato.

7. **Layout do PDF:** o título de seção pode ficar sozinho no pé da página ("Uso e cuidados" na página 8,
   texto na 9), e o cabeçalho de uma tabela de materiais pode se separar das linhas (v1, "Consumíveis"). Em
   `step_guide.py`, `closing` e `sources` não usam `KeepTogether` com o título.

8. **Preflight sem modo para guia.** `parametric-cad/SKILL.md` manda rodar o `preflight` em modo `cad` ou
   `book`. Nenhum dos dois testa o que o guia usa (reportlab e pypdf). Usei `cad` e conferi as bibliotecas
   à parte.

9. **Requisitos para projetos sem CAD.** `project-requirements/SKILL.md` pede `requirements.json`
   versionado com origens, e `regras-comuns.md` pede que cada dado seja classificado. Mas o guia
   (`guia.json`) não tem campo de origem nem de status por item ou medida. A classificação ficou só no texto
   da conversa e nas observações ("Você já tem", "Proposta"). Não está claro se reparos devem usar o
   registro de requisitos.

10. **Tarefa da criança: a lista `ADULT_ONLY` não pega trabalho em altura nem escada.** Num armário aéreo,
    o risco principal para a criança é ficar embaixo da porta ou subir na escada. O validador não pega
    isso; a regra só ficou na seção de segurança, escrita pelo executor.
