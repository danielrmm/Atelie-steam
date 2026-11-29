# Conexões e integridade de entrega

## Requisitos de aceitação
1. Identificar pares de sólidos com contato planar de área positiva, sem confundir linha, ponto ou folga com contato superficial.
2. Registrar a solução proposta e a função de cada interface; alertar sobre contatos sem decisão, ferramentas indisponíveis e reforços não modelados.
3. Renderizar um guia de técnicas de união com figuras vetoriais originais, não imagens externas sem licença. A figura genérica deve ser identificada como tal.
4. Vincular o plano de corte e o relatório de conexão ao JSON exato do projeto; rejeitar cobertura incompleta e revisão desatualizada.
5. Preservar as operações existentes e regressões. Nenhum teste computacional libera fabricação.

## Decisões e limites
A detecção usa interseção de faces coplanares com normais opostas. Tolerância de distância 1e-6 mm e área mínima 1e-5 mm²; resultados não equivalem a contato físico efetivo. O agente escolhe o método após análise, não há solver de juntas. Superfícies curvas, uniões com folga, resistência, ferragens, folgas de montagem, caminho de inserção, cura, acesso e ferramentas continuam independentes. A declaração de reforço exige ID existente e contato com as duas peças, mas não prova função ou capacidade. A auditoria é de consistência documental, não assinatura ou garantia de integridade contra adulteração.

## Padrão de documentação
Manual principal em PDF; figuras de técnicas, vistas CAD, fichas cotadas e plano de corte. Identificar visualizações conceituais e esquemáticas. Incluir como conectar cada par, materiais, ferramentas, etapas, controles e riscos. Arquivos computacionais separados. Priorizar fabricação com ferramentas disponíveis, propor acessórios quando justificados. O próximo incremento deve incorporar reforços reais ao modelo e recalcular quantitativos.
