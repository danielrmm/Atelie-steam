# Atritos — I01

Cada atrito cita o arquivo e o trecho do pacote. A gravidade é a do ponto de vista de um executor sem contexto.

1. **`holes` com raio, sem documentação** (maior). Em `woodworking-freeform/SKILL.md` se lê "furos circulares", e no exemplo `engine/examples/carrinho-rodas-sint.json` aparece `"holes": [[60, 60, 5]]`. Nenhum SKILL.md diz se o terceiro número é raio ou diâmetro. Interpretei como diâmetro e as folhas de traçagem saíram com Ø 9 mm. Só percebi ao inspecionar as páginas, e precisei de uma revisão R002.

2. **`normalize_tools` inacessível pelas portas indicadas** (maior). `project-requirements/SKILL.md` diz: "`normalize_tools` converte nomes livres". Mas a operação não existe no `workflow.py` (lançador `atelie.py`) nem no `project_cli.py`. Precisei importar `project_brief` direto. Além disso, "esquadro pequeno" e "grampos (a comprar...)" não foram reconhecidos (`unknown`) e sumiram da lista normalizada. Sem conferência manual, o caderno pediria "Confirmar ferramentas (esquadro, grampos)" para ferramentas que o usuário declarou.

3. **`technical` em `export_builder_documents` é ambíguo** (maior). `technical-drawing/SKILL.md` e `atualizacao-0.9.2.md` não dizem se `technical` é o relatório de `review_technical` ou as entradas dele. Passei o relatório e recebi `native_failed` com o erro `got multiple values for keyword argument 'construction'`. A mensagem não diz o que corrigir.

4. **Estrutura do livro (`book`) e do `execution_plan` só nos testes** (maior). Os campos de `book` (stages com exatamente title/add/instruction/check, inventory, assignments, stock_basis, records, family, cut_settings, title) e de `execution_plan` (purchases com unit_price_brl, steps com adult/child) não estão em nenhum SKILL.md nem no `fluxo-0.9.1a.md`. Precisei ler `test_094_generic.py`, `assembly_manual.py` e `builder_documents.py`.

5. **Carga que não é peça e fica acima do envelope** (médio). Em `parametric-cad/SKILL.md`, "Componentes ... em `components` com massa, posição e caixa". O `check_components` recusa componente fora do envelope das peças. O iPad apoiado (centro de massa real a ~97 mm) passa da altura do suporte (90 mm), e tive de rebaixar o centro para 80 mm. Isso não muda as forças críticas, mas subestima a altura do centro de massa e a energia. Também não há `kind` para "carga de uso"; usei `other`, e ele aparece em `componentes.csv`, ao lado das ferragens.

6. **Força de uso só pode ser aplicada em peça** (médio). Em `review_technical`, a força de cada caso precisa estar num ponto do sólido. O toque na tela (a 171 mm) só pode entrar como `force_points`, que gera indicador e não caso com margem. O caso TOQUE foi aplicado na quina de apoio, a 90 mm, o que é otimista. Nenhuma instrução trata de objetos que carregam outro objeto.

7. **Furos de parafuso tratados como aberturas** (menor). `safety-assessment/SKILL.md` fala em "dedos em furos de 8–25 mm". Furos de Ø 4,5 mm que recebem parafuso viraram 14 bloqueios "verificar abertura montada", e a trilha os chamou de "círculos". Falta como declarar que o furo fica ocupado.

8. **Concepção sem operação dedicada** (menor). `product-concept-design/SKILL.md` pede forças nos quatro sentidos por conceito e cita `review_concepts`/`link_concept`, mas não explica como gerar os números antes do CAD detalhado. Usei `create_project` e `screen_stability` em modelos simplificados (baixo nível, "exploração"). Outro executor pode pular isso ou inventar números.

9. **Confirmação por "recomendação aceita"** (menor, de protocolo). `fluxo-0.9.1a.md` diz: "Não marcar `confirmed` com base em inferência do agente". Quando o usuário responde "fico com o que você recomenda", não fica claro se o envelope e a classe contam como confirmados. Marquei como confirmados, citando a frase como evidência, e mantive os itens que vieram só de sugestão como `proposal`, depois confirmados com `confirm_requirements`.

10. **Régua-guia e `guide_offset_mm`** (menor). Em `project-orchestrator/SKILL.md` se lê "Pergunte a distância lâmina–borda ... quando houver régua-guia". O usuário não tem régua-guia, mas o caderno descreve "uma guia reta paralela" no corte. Não perguntei. Não está claro se o plugin deveria sugerir uma régua improvisada e medir o afastamento.

11. **Saídas do motor com problemas editoriais** (menor):
    - página quase vazia (14 no R001);
    - "unspecified" no anexo;
    - "Adulto parafusa.." duplicado;
    - moldes 1:1 para peças retangulares, contrariando `technical-drawing/SKILL.md` ("Retas vão cotadas").

12. **Documentos desatualizados no pacote** (menor):
    - `README.md` do plugin diz "Ateliê & STEAM 0.1.0 ... Oito fluxos", mas há 13 skills;
    - `fluxo-conversacional.md` (0.7.6) recomenda `project_cli.py` direto, o que contradiz o fluxo protegido de `parametric-cad/SKILL.md`;
    - `regras-comuns.md` aponta o histórico em `docs/historico/` sem dizer qual versão vale.

13. **Alteração do brief sem trilha própria** (menor). Corrigi as ferramentas do brief depois do CAD R002 (brief v2), e só o export de documentos usou o brief novo. O fluxo não tem operação de "emenda de brief" equivalente ao `amend_requirements`. O hash do brief muda sem registro de motivo, por isso guardei `brief-v1.json` à mão.
