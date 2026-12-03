# 0.9.1e — validação integrada do ciclo corretivo

A validação não equivale a liberação para fabricação. Os quatro modelos são sintéticos, com requisitos confirmados apenas em simulação, estoque/densidades/cargas hipotéticos e conexões deliberadamente incompletas. O caso ocupável não reproduz um projeto pessoal. O objetivo é avaliar a capacidade do motor de distinguir estudo de projeto resolvido. Não houve avaliação por iniciante, marceneiro, impressão física ou execução em novo chat/iPad.

## Reproduzir

`python adapters/validation_cases.py truck exports/qa --documents` (também kombi, bench, shelf). Requer o ambiente CAD/VTK/PDF já documentado. O script usa run_workflow para criar, revisar tecnicamente e exportar documentação; o caso ambíguo é bloqueado antes da CLI. A configuração de teste não é recomendação de material/carga. A regressão rápida usa `python adapters/test_validation_cases.py`. Os testes de mutação isolam a auditoria externa com mock; a execução integral usa a auditoria real.

## Resultados observados

| Caso | Classe | Peças | Margem sob empurrão hipotético (mm) | Caderno / anexo / mapa (p.) | Molde selecionado (folhas) |
|---|---|---:|---:|---|---:|
| Ocupável | C | 4 | 190,47 | 13 / 8 / 1 | 24 |
| Veículo de mesa | A | 4 | 32,46 | 13 / 6 / 1 | 2 |
| Banco | B | 3 | -756,23 | 12 / 7 / 1 | 4 |
| Estante | B | 4 | -449,79 | 13 / 7 / 1 | 6 |

Todos M2, auditoria documental 7/7, nenhum liberado. A estrutura ocupável não tem caminho de compressão demonstrado para o tampo. Banco: carga humana exige verificações adicionais. Estante: ancoragem não validada. Nenhuma análise estrutural global ou seleção de fixações validada nesses quatro casos. Apenas um molde selecionado por caso; não são conjuntos completos para fabricar.

## Correções

A auditoria externa agora compara os moldes com as entradas originais, exige IDs únicos, identidade CAD, total de folhas e hashes internos; exige os três PDFs e suas contagens positivas; rejeita caminhos externos/links simbólicos de arquivos e sinal de liberação indevida. Registra etapas sem planejamento prático além das etapas sem tempo. Não é assinatura inviolável. Mantém as operações existentes.

## Matriz de aceitação (17 tópicos)

| # | Tópico | Estado | Evidência / lacuna |
|---|---|---|---|
| 1 | Decisões | Parcial | M3 e especificações existem; quatro casos ainda M2, sem solução automática completa. |
| 2 | Requisitos | Computacional | Gate impede falta de classe/dados essenciais; confirmar conversa real. |
| 3 | Escala | Computacional | Caso ambíguo bloqueado; três classes exercitadas. |
| 4 | Interfaces | Parcial | Revisão de construção existente; ligações não dimensionadas integralmente. |
| 5 | Desenhos | Parcial | Fichas, mapa e moldes; impressão e cobertura executiva completa pendentes. |
| 6 | Materiais | Parcial | Catálogo nominal e origem de estoque; cotação regional real não feita. |
| 7 | Travamento | Parcial | Caminho de compressão e estabilidade; resistência lateral não calculada. |
| 8 | Mau uso | Parcial | Cargas ilustrativas; falta dimensionamento e redesenho validado. |
| 9 | Segurança geométrica | Parcial | Recortes inventariados; sondas, vãos montados, bordas e pontas não verificados integralmente. |
| 10 | Linguagem | Parcial | Caderno/anexo separados; leitura humana e compactação pendentes. |
| 11 | Participação infantil | Parcial | Atividades condicionadas; experiência familiar não testada. |
| 12 | Coerência | Computacional parcial | Auditoria cobre peças e moldes selecionados, não prova todas as cotas executivas. |
| 13 | Tolerâncias | Parcial | Intervalos e ajuste declarado; vãos arbitrários e instrução de ajuste ainda incompletos. |
| 14 | Pipeline | Computacional | Execução nativa local e bloqueio explícito; host real não validado. |
| 15 | Compras e tempo | Parcial | Subtotais e campos ausentes explícitos; orçamento/cotação não concluídos. |
| 16 | Avisos | Parcial | Separação dos bloqueios; ainda há repetição no manual legado. |
| 17 | Histórico | Computacional | Revisões consecutivas e diferenças verificáveis; só se anterior disponível. |

## Critérios para seguir

Não considerar ciclo fechado ou versão 1.0 pronta. Priorizar 0.9.1e.1: completar especificações e alternativas para ligações/estabilidade, material real e ajustes em uma miniatura de baixo risco; refazer documentos com avaliação de iniciante; depois ampliar a móvel e estrutura ocupável. Testar diretamente no host antes de integrar inventário. Não usar resultados sintéticos como critérios normativos ou aprovação física.
