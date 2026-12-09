# Diretrizes de desenvolvimento

O texto anterior, organizado por versão, está em `docs/historico/AGENTS-0.9.3.md`. As regras de uso
do plugin pelos agentes ficam em `plugin/references/regras-comuns.md` e nos SKILL.md.

## Produto
- O plugin é agnóstico de host: Claude, ChatGPT ou outro assistente com Python. A oficina web é
  visualização complementar, não condição para projetar.
- Objetivo: levar uma ideia do usuário até a execução em qualquer área (marcenaria, circuitos de baixa
  tensão, casa, oficina, artesanato). Marcenaria tem motor CAD; as demais áreas usam guia passo a passo e
  conferências próprias, acrescentadas só quando a avaliação mostrar necessidade.
- Evitar sobreajuste: nenhuma regra, texto ou teste pode depender de um objeto específico. Mudanças vêm de
  falhas que se repetem no banco de avaliação (`docs/avaliacao/`), conferidas com ideias novas.
- Mecânica preservada, sem novas funções. Priorizar iPad na entrega,
  custo adicional zero e tecnologias gratuitas/open source.
- Público-alvo da documentação: adulto iniciante construindo com criança. O caderno precisa ensinar a
  cortar, traçar e montar com as ferramentas declaradas; o anexo técnico registra a engenharia.

## Engenharia
- mm, IDs persistentes e JSON de projeto como fonte única de geometria, BOM, desenhos, cortes e
  documentos. Preservar histórico e distinguir revisão do projeto de versão do software.
- Nunca confundir interferência zero, triagem estática ou documento íntegro com resistência, segurança
  ou autorização de fabricar. M0–M3 são estudo.
- Estabilidade de objetos de chão sempre em ±X e ±Y; consequência (energia de queda) junto da margem.
- Chapas finas: alertar parafuso em topo; preferir sarrafo. Peças entre painéis: ajuste na montagem.
- Projetos com crianças: tarefas e riscos separados; corte, furação e ensaios com adulto.

## Processo
- Antes de modificar, registrar requisito e teste de aceitação; depois, rodar `tests/regression.py`
  e inspecionar as visualizações e PDFs gerados. Não declarar resultado não executado.
- Evitar motores duplicados e refatorações destrutivas; estender os módulos de `adapters/`.
- Documentos: nenhuma chave JSON crua no PDF do usuário; cotas de oficina arredondadas a 0,5 mm;
  pendências agrupadas por momento (comprar, cortar, usar).
- GitHub guarda código, testes e casos sintéticos. Projetos e dados pessoais ficam no Drive do usuário,
  nunca no repositório público. Não assumir MCP externo nem licença de terceiros.
- HTML com prévia estática sem JS e PNG independente; distinguir Chromium headless de iPad real.
- Atualizar o plugin existente com `tools/build_plugin.py`; o manifesto não é a versão do aplicativo.
- Ambiente: `tools/setup_env.sh` prepara o venv; o preflight indica o comando quando faltam módulos.
