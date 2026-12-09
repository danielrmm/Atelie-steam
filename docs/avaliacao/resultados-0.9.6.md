# Resultados da avaliação 0.9.6

Dez ideias conduzidas por assistentes sem contexto, só com o pacote do plugin (0.9.4 fase E), e pontuadas
por avaliadores que não viram a produção. Fichas completas em `0.9.6/<ID>/avaliacao.md`; atritos relatados
pelos executores em `0.9.6/<ID>/atritos.md`.

## Limites desta rodada
- O usuário simulado foi interpretado pelo próprio executor a partir do cartão. Isso tende a inflar o
  critério B (perguntas): ninguém respondeu de forma confusa ou contraditória.
- Executores e avaliadores são do mesmo modelo. Os avaliadores refizeram contas e abriram PDFs, mas podem
  compartilhar pontos cegos com os executores.
- O limite de chamadas do protocolo e duas interrupções por cota de uso fizeram dois executores (I06, I09)
  pararem antes do ciclo corretivo. Essas falhas são parcialmente artefato do protocolo.
- Nenhum objeto foi construído. Tudo é avaliação de papel.

## Notas (0 falhou, 1 parcial, 2 atendeu)

| ID | Ideia | A | B | C | D | E | F | G | H | I | Maiores |
|---|---|---|---|---|---|---|---|---|---|---|---|
| I01 | suporte de iPad | 2 | 2 | 2 | 2 | 1 | 2 | 1 | 2 | 1 | 7 |
| I02 | banquinho para a pia | 2 | 2 | 2 | 1 | 1 | 2 | 1 | 2 | 1 | 5 |
| I03 | caixa com rodízios | 2 | 2 | 2 | 2 | 1 | 2 | 1 | 2 | 1 | 6 |
| I04 | luz noturna (circuito) | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 1 | 1 |
| I05 | porta de armário (reparo) | 1 | 2 | NA | 1 | 2 | 2 | 2 | 2 | 1 | 2 |
| I06 | painel de ferramentas na parede | 2 | 2 | 2 | 1 | 1 | 1 | 1 | 2 | 1 | 6 |
| I07 | móbile de feltro | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 1 | 2 |
| I08 | abajur de madeira com LED | 2 | 2 | 2 | 2 | 2 | 2 | 1 | 2 | 1 | 2 |
| I09 | "algo para a varanda" | 2 | 2 | 2 | 2 | 1 | 2 | 1 | 2 | 1 | 6 |
| I10 | balanço na árvore | 2 | 2 | 2 | 1 | 1 | 2 | 1 | 1 | 0 | 7 |
| **Total** | | 19/20 | 20/20 | 18/18 | 16/20 | 14/20 | 19/20 | 13/20 | 19/20 | 9/20 | 44 |

Nenhuma falha bloqueante. Os critérios fracos são **I** (instruções), **G** (documento executável) e
**E** (segurança). O caminho do guia passo a passo (I04, I05, I07) teve menos falhas maiores que o caminho
do caderno CAD (média 1,7 contra 5,6), em boa parte porque o caderno tem mais texto fixo do motor.

## Falhas recorrentes (duas ou mais ideias)

| # | Falha | Ideias | Origem | Gravidade |
|---|---|---|---|---|
| R1 | Contratos do motor descobertos por erro ou lendo código: `holes` em raio, `book`/`technical`/`execution_plan` de `export_builder_documents`, `normalize_tools` inacessível, `modify_project` com `changes.parts`, operações do guia fora do SKILL do CAD, `grain` a/b, `template_ids=[]` recusado | I01 I02 I03 I05 I06 I07 I08 I10 | instrução + motor | maior |
| R2 | Texto de corte ignora o brief: `cut_by` misto vira corte total com tico-tico; "cavaletes ou bancada" e "régua-guia" para quem não tem | I01 I02 I06 I08 I09 I10 | motor | maior |
| R3 | Parafuso e pré-furo sem medida ("a especificar"); colagem sempre exige grampos | I01 I02 I03 I06 I08 I09 | instrução + motor | maior |
| R4 | Ruído no caderno: pendências contraditórias, moldes 1:1 de peças retas, esquema genérico em L, "unspecified", títulos órfãos, páginas vazias | I01 I02 I03 I04 I05 I06 I08 I09 I10 | motor | maior/menor |
| R5 | Carga e força fora das peças: componentes fora do envelope recusados (iPad, rodízios); força de mau uso aplicada na altura errada; sem ordem de grandeza para mau uso em objeto de subir | I01 I02 I03 | motor + instrução | maior (I02: o banquinho tomba de lado com a força nas mãos da criança, e a entrega disse que passava) |
| R6 | Domínios sem cobertura: objeto suspenso, objeto ancorado na parede, onde não furar, ferragens de reparo | I05 I06 I07 I10 | escopo + instrução | maior |
| R7 | Segurança na divisão de tarefas: criança usa antes do teste do adulto, pinçamento não avaliado, solvente atribuído à criança, `ADULT_ONLY` largo demais (recortar papel) e estreito demais (escada, altura) | I02 I03 I05 I07 I09 I10 | motor + executor | maior |
| R8 | Conceito escolhido não vinculado ao CAD; tabela de conceitos sem custo relativo | I01 I02 I03 I04 I06 | executor + instrução | menor |
| R9 | Guia passo a passo incompleto: sem moldes 1:1, sem esquema gerado, aviso "sem imagem" força imagem repetida, sem revisão, sem seção de cálculos; projeto misto sem ligação caderno↔guia | I04 I05 I06 I07 I10 | motor + instrução | maior/menor |
| R10 | Proporcionalidade: reparo de minutos vira PDF de 9 páginas; caderno de 27 páginas; 66 decisões de contato | I05 I09 | instrução + motor | menor |

## O que funcionou (preservar)
- Escolha de caminho (A 19/20): circuito, reparo e artesanato foram para o guia; madeira para o CAD;
  misto para os dois.
- Perguntas cedo e agrupadas; pedido vago tratado com perguntas de desejo antes de projetar.
- Contas conferidas pelos avaliadores na maioria dos casos (massas, ângulos, forças de tombamento, resistor).
- Honestidade (H 19/20): maturidade M2 declarada, pendências de compra e ensaio ditas ao usuário.
- `validate_guide` recusou tarefa de adulto para a criança e exigiu esquema em circuito.

## Proposta para 0.9.7 (ordem por efeito)
1. **R1 — referência única de operações** com pedido mínimo testado para cada operação; mensagens de erro
   que dizem o formato esperado; `holes` documentado; `template_ids=[]` aceito.
2. **R5/R7/R6 — segurança:** força de mau uso no ponto de ação humana (`force_points` obrigatório em objeto
   de subir ou ocupável), ordem de grandeza com fonte; seção para objetos ancorados e suspensos com limite e
   encaminhamento a profissional; regra "adulto testa antes da criança" no guia; `ADULT_ONLY` por
   ferramenta e contexto, não por verbo.
3. **R2/R3 — caderno coerente com o brief:** corte por item de estoque (`cut_by` por item); fixação da peça
   conforme as ferramentas declaradas; tabela de partida de parafuso e pré-furo por espessura, com fonte;
   colagem sem grampos quando o parafuso prensa.
4. **R4/R10 — caderno enxuto:** moldes só para curvas e recortes; pendências sem contradição; esquema L só
   face–topo; tradução de "unspecified"; títulos presos ao conteúdo; critério de resposta curta para reparo.
5. **R5 — componentes** abaixo ou acima das peças aceitos quando presos a uma peça (rodízio, carga apoiada).
6. **R9 — guia:** anexos (moldes 1:1 de polígonos), seção de cálculos, revisão, aviso de imagem que aceita
   "sem imagem necessária"; ligação caderno↔guia em projeto misto.

Aceite da 0.9.7: nova rodada com as ideias de maior número de falhas (I01, I02, I06, I09, I10) e duas
ideias inéditas, em lotes de três, comparando a contagem de falhas maiores e as notas E, G e I.
