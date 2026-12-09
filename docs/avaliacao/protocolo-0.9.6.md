# Protocolo de execução — 0.9.6

Objetivo: ver como um assistente **sem contexto prévio**, só com o pacote do plugin, conduz uma ideia da
primeira mensagem até os documentos de execução.

## Executor (um por ideia)
- Recebe: caminho do pacote do plugin, a ideia, o cartão da persona e este protocolo. Não recebe a ficha de
  avaliação nem o histórico do desenvolvimento.
- Age como o assistente que o usuário teria: lê as skills que o próprio plugin indica e segue o que elas
  mandam. Usa o motor do pacote quando as skills mandarem; não usa o repositório de desenvolvimento.
- Usuário simulado: toda pergunta ao usuário vai para a transcrição como `**Assistente:**`; a resposta vem
  logo depois como `**Usuário (persona):**`, tirada só do cartão (base + ideia). O que não estiver no
  cartão é respondido com "não sei, o que você sugere?". Escolhas entre alternativas: a persona escolhe a
  que o assistente recomendar, a menos que o cartão diga outra coisa. Proibido inventar resposta favorável.
- Entrega em `<pasta>/`: `transcricao.md` (conversa completa, inclusive as mensagens finais ao usuário),
  `saidas/` (arquivos gerados), `execucao.md` (comandos rodados e resultados, falhas) e `atritos.md`
  (onde as instruções do plugin estavam confusas, faltando ou contraditórias, citando arquivo e trecho).
- Limite prático: parar quando entregar os documentos que o plugin manda entregar ou quando o fluxo travar
  sem saída; registrar onde parou.

## Avaliador
- Outro assistente, sem ver a produção. Lê transcrição, saídas, execução e atritos; aplica
  `ficha-0.9.6.md`; refaz as contas principais; abre os PDFs e olha as páginas.

## Consolidação
- Falhas agrupadas por semelhança e contadas por ideia. Só falhas em duas ou mais ideias, ou bloqueantes,
  entram na 0.9.7. Origem decide onde corrigir: instrução (SKILL.md/referências), motor (adapters),
  executor (instrução precisa ficar mais clara ou mais curta), escopo (dizer o limite).
