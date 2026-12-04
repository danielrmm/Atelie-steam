# 0.9.1e.1 — plano e aceitação

Objetivo: executar o motor no host de desenvolvimento, demonstrar detecção → redesenho → recálculo em uma miniatura sintética e tornar a entrega legível sem promover estudo a projeto aprovado.

1. Reproduzir instalação isolada e preflight CAD real. Aceitação: criação, STEP, JSON e CSV produzidos pelo motor; ausência de dependências reportada com ação concreta.
2. Introduzir revisão de ciclo corretivo reexecutando análises das revisões consecutivas. Aceitação: reconhecer melhoria de caminho de compressão e decisões; manter bloqueios de material, ensaios e dados simulados; rejeitar revisão/brief incompatíveis e não permitir redução silenciosa dos casos de carga.
3. Usar miniatura estática de mesa, sem rodas/eixos/peças destacáveis, com teto inicialmente sem apoio e geometria corrigida. Dados de teste não equivalem a ferramentas, estoque ou confirmação do usuário.
4. Regenerar caderno, anexo, moldes completos e dados de ambas as revisões. Aceitação: identidade CAD, alocação completa, decisões para os contatos atuais e etapas práticas explícitas; estudo sintético identificado na capa e metadados.
5. Corrigir paginação composta e explicar as pendências construtivas no caderno do construtor. Aceitação: uma numeração visível por página, sem conteúdo dos rodapés anteriores; inspeção visual e testes de regressão.
6. Executar regressão existente e novos testes; salvar código no repositório e entrega de consulta privada. Não alegar impressão, construção, avaliação de iniciante ou teste de Safari/iPad físico.

Posteriores: confirmar estoque/ferramentas de um projeto real, avaliação humana, impressão e ensaios adequados. Inventário e 1.0 aguardam essas verificações.

## Execução observada

- Ambiente isolado Python 3.12: criação e exportação STEP/JSON/CSV nativas concluídas; sem alterar o Python global.
- Miniatura sintética R001 → R002: origem de TOP [0,0,77] → [0,0,76] mm. Caminho de compressão de TOP passa a alcançar a base. Duas interfaces antes sem decisão; quatro interfaces atuais com proposta de colagem e controles longitudinais. Não há prova de resistência ou rigidez.
- Maturidade permanece M2: compensado, espessura, densidade e disponibilidade de adesivo são hipóteses; inspeções e ensaios não realizados. Não converter simulação em material medido para alcançar M3.
- Documentos R002: caderno 17 páginas, anexo 12, mapa 1 e oito folhas de molde cobrindo as quatro peças. Auditoria nove controles, incluindo recomputação integral do ciclo a partir das entradas.
- Regressão sem navegador: 259 testes unittest em 17 suítes, incluindo 15 do ciclo corretivo e teste nativo no layout empacotado; regressões legadas também concluídas. Python 3.13 e navegador são cobertos pela CI quando executada.
- Revisão independente encontrou um resumo de ciclo adulterável com hashes atualizados; corrigido para recalcular resultados, com regressão de mutação. Encontrou texto infantil em fluxo adulto; corrigido. Entrega original aprovada na auditoria atual e versão adulterada rejeitada.
- Limites: não houve construção, impressão calibrada, avaliação por iniciante nem uso físico de Safari/iPad. Instalação local de Chromium falhou no download; não alegar testes locais de navegador. Nenhum avanço para 1.0.

## Contrato do comparativo

`review_corrective_cycle(brief, previous, current, context)` recebe dois objetos com `project`, `construction` e `technical`. Exige revisões consecutivas e mesmo brief, cargas, densidades, apoios e parâmetros analíticos. Aceita alterar as transferências de compressão quando o CAD muda. Redução da margem solicitada é recusada. Alteração de carregamento exige novo estudo, não comparação direta.

`export_builder_documents(..., evidence_context={kind,basis}, corrective_previous=previous)` recalcula o ciclo; a auditoria também o recalcula para detectar resultados editados, mesmo quando os hashes do pacote são atualizados. Não é assinatura inviolável ou certificação dos dados declarados. Retém a interface legada e identifica origem não especificada nos casos antigos.

Fonte de instrução de colagem: Tekbond, página Cola Madeira, seção Modo de uso, consultada em 04/12/2026 UTC (03/12 local). Aplicação uniforme em uma face, união antes da secagem, manter pressionado; secagem total declarada de 24–48 h variável com condições. URL: https://www.tekbond.com.br/produtos/colas-e-adesivos/cola-pva/cola-madeira . Não demonstra capacidade desta junta de compensado nem disponibilidade local.
