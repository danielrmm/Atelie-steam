# Regras comuns do Ateliê & STEAM

Valem para todas as skills. Os SKILL.md descrevem o estado atual; o histórico por versão está em
`docs/historico/` (no pacote: `skills/parametric-cad/engine/docs/historico/`).

## Honestidade de evidência
- Não inventar resultados, arquivos, execuções, medidas, estoque, preços, tempos, ferramentas, fixações,
  fontes nem confirmações do usuário. Dado ausente vira pendência específica ou hipótese rotulada.
- Classificar cada dado: confirmado pelo usuário, medido, referência externa (com fonte), proposta do
  agente (aguarda confirmação), hipótese de projeto, calculado ou pendente.
- Distinguir conceito, verificação computacional e ensaio físico. Interferência zero, malha fechada,
  render ou triagem estática não provam resistência, estabilidade real nem segurança.
- Maturidade: M0 ideia, M1 entrada para modelagem, M2 geometria verificada, M3 completude declarativa
  das uniões. Nenhuma delas libera fabricação ou uso. Não atribuir M4–M6 nem certificação.

## Crianças e família
- Corte, furação, solda, ferramentas elétricas, cola quente, solventes, tomada e ensaios de carga são
  do adulto.
- Tarefas infantis são propostas por tarefa, material e supervisão, nunca obrigatórias, e precisam
  dizer o que exatamente a criança faz (ex.: "medir a altura da janela: 170 mm").
- Não ensaiar carga com criança. Atividade pedagógica não substitui análise de risco.

## Requisitos e decisões
- Mudar ou retirar requisito de origem `user` exige decisão registrada do usuário. Proposta do agente
  usa origem `proposal` até ser confirmada.
- Diante de conflito (ex.: segurança × requisito), apresentar alternativas com consequências
  numéricas e obter a decisão; não proibir em silêncio nem decidir pelo usuário.
- Estabilidade de objetos de chão: comparar conceitos sempre nos quatro sentidos (±X, ±Y), nunca em um só.

## Ambiente e host
- O plugin é agnóstico de host (Claude, ChatGPT ou outro). Verificar capacidades reais (Python,
  dependências, entrega de arquivos, prévia de imagem) antes de prometer.
- Motor: `skills/parametric-cad/scripts/atelie.py --locate` e `preflight`. Sem dependências, preparar
  ambiente com `tools/setup_env.sh` (no pacote: `skills/parametric-cad/engine/tools/setup_env.sh`).
  Se não houver executor, dizer exatamente o que impede o CAD; modo degradado fica rotulado.

## Entrega
- Primeiro prévias PNG na conversa, depois PDFs individuais e STEP em arquivo separado; ZIP é
  complemento (`entrega-ipad.md`).
- Documentação passo a passo (qualquer tipo de projeto): `documentacao-passo-a-passo.md`.
- Português do Brasil, milímetros e SI. Cotas de oficina arredondadas a 0,5 mm; decimais completos só
  em dados computacionais.
- Dados pessoais e projetos do usuário ficam fora do repositório público.
