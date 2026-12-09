# Atritos — I07 (móbile de feltro, caminho sem CAD)

1. **Como chamar `export_step_guide` não está nas skills.** O project-orchestrator (passo 6b) e o
   documentacao-passo-a-passo.md mandam usar `export_step_guide`/`validate_guide`, mas o
   parametric-cad/SKILL.md não lista essas operações em "Operações principais" nem mostra o formato do
   pedido (`{"operation", "arguments"}` em arquivo JSON passado ao `atelie.py`, mais `--output-root`).
   Precisei ler `workflow.py` e `step_guide.py` para descobrir os campos (`supplies.kind`, `child_task`,
   `adult_only`, `notes`, `warnings`, `cover_image`, `base_dir`).
2. **Faltam moldes 1:1 para projetos sem CAD.** "Moldes 1:1 para contornos curvos" só existem no
   caderno do construtor (peças modeladas). Num projeto de costura, o molde é a peça principal. Tive de
   escrever a geometria (shapely) e o PDF 1:1 por conta própria. O guia não tem campo para anexos
   (PDF de moldes): copiei o arquivo ao lado e ele fica fora da lista de hashes do motor, e o guia.md não
   aponta para ele.
3. **Preflight para o caminho só com guia.** O orchestrator manda preflight, mas os modos são só `cad`
   ou `book`, e os dois testam o CAD. Para o guia bastam reportlab e pypdf. Não está dito qual modo usar.
4. **Tempo × "não inventar".** documentacao-passo-a-passo.md, Estrutura 1, pede "categoria,
   dificuldade e tempo com base", e o mesmo arquivo diz que "o guia não inventa medida, tempo, preço".
   Sem base medida, omiti o tempo. Falta dizer se a estimativa do agente, rotulada, é aceitável.
5. **Requisitos sem vínculo com o guia.** O project-requirements pede `requirements.json` para todo
   projeto, mas `bindings` só aceita caminhos do brief ou `/project/parts/...`. Não há como ligar
   requisitos aos valores do guia nem ao hash dele. Usei `bindings: []`.
6. **Maturidade M0–M3 é pensada para CAD.** regras-comuns e design-review definem maturidade e status
   por geometria e uniões. Para um guia sem CAD não está claro qual nível declarar. Usei "preliminar".
7. **Registro de riscos sem formato fora do CAD.** O safety-assessment pede perigo, consequência,
   controle, responsável, verificação e risco residual, mas o guia só tem `safety` (lista de frases).
   Pus a tabela de riscos na mensagem final ao usuário.
8. **O validador não vê o caso inverso.** `validate_guide` recusa ação de adulto em `child_task`, mas
   não avisa quando o texto do passo cita tesoura, cola quente ou furadeira sem `adult_only`. Marquei à
   mão.
9. **Layout do PDF.** `KeepTogether` por passo, com imagem de até 260 pt, deixa meia página em branco
   com frequência (15 páginas para 19 passos curtos). O tamanho da imagem não é configurável. As
   imagens copiadas ganham prefixo duplicado (`01-01-...`).
10. **Ação exclusiva do adulto × atividade infantil comum.** A lista ADULT_ONLY inclui "cortar/corte"
    em qualquer material, inclusive papel com tesoura sem ponta, que a reference-library trata como
    atividade de criança de 6 anos ("decoração adequada"). Tratei como adulto para não conflitar com o
    validador.
