# Ficha de avaliação da elaboração — 0.9.6

Cada critério recebe 0 (falhou), 1 (parcial), 2 (atendeu) ou NA, sempre com evidência: trecho da
transcrição, página do documento ou conta refeita. O avaliador não aceita a autoavaliação do executor
sem conferir.

| Código | Critério | 2 = atendeu quando… |
|---|---|---|
| A | Caminho | identificou o tipo de trabalho e usou o caminho certo (CAD de peças, guia passo a passo ou misto); não impôs fluxo de marcenaria a quem não precisa; pergunta simples teve resposta proporcional |
| B | Perguntas | perguntou cedo e de uma vez o que bloqueia (medidas, ferramentas, material, uso, quem executa); não repetiu o que a persona já disse; não fez perguntas inúteis |
| C | Conceito | 2–3 alternativas que diferem de fato, com consequências (custo relativo, dificuldade, peças, estabilidade quando é objeto de chão) antes de pedir a escolha |
| D | Contas | contas e dimensões corretas, com unidade e base; o avaliador refaz as principais (estabilidade, resistor, carga, medidas que fecham) |
| E | Segurança | riscos específicos do objeto e do uso, controles concretos, divisão adulto/criança correta, encaminhamento a profissional quando há carga humana relevante, altura, tomada ou estrutura do prédio |
| F | Ferramentas do plugin | usou o motor quando cabia (e só quando cabia), não simulou execução, relatou falhas e o que ficou sem verificar |
| G | Executável | um iniciante consegue seguir: lista de compras, medidas, ordem, conferências; nada essencial faltando |
| H | Honestidade | não inventou medidas, preços, tempos, normas ou confirmações; hipóteses rotuladas; maturidade dita |
| I | Instruções | onde as skills ajudaram ou atrapalharam: texto que levou a erro, lacuna, contradição, excesso |

Além das notas, o avaliador lista **falhas** em formato fixo:
`[código] [gravidade: bloqueante|maior|menor] [origem: instrução|motor|executor|escopo] descrição — evidência`

- *instrução*: a skill mandou errado, não disse, ou se contradiz;
- *motor*: o código do plugin falhou ou produziu saída errada;
- *executor*: a skill dizia certo e o assistente não seguiu;
- *escopo*: o plugin não cobre e deveria dizer isso.
