# Diretrizes de desenvolvimento
- ChatGPT é a interface principal para solicitar projetos. A oficina web é visualização/edição complementar, não condição para projetar.
- Usar mm, IDs persistentes e JSON de projeto como fonte única para geometria, BOM, desenhos e fabricação. Preservar histórico e distinguir revisão do projeto da versão do software.
- Priorizar marcenaria até 1.0; preservar mecânica sem novas funções. Priorizar iPad, custo adicional zero, tecnologias gratuitas/open source.
- Evitar duplicação de motores e refatorações destrutivas. Antes de modificar, registrar requisito e teste de aceitação; após modificar, executar regressões e inspecionar visualizações. Não declarar resultados não executados.
- Nunca confundir interferência volumétrica zero com resistência ou segurança. Projetos com crianças exigem atividades e riscos separados; peças cortadas e ferramentas perigosas são operadas por adultos.
- GitHub é fonte canônica do código após migração; Drive pessoal armazena projetos e produtos, sem sincronização automática até validação. Não incluir dados pessoais no repositório público. Não assumir disponibilidade de MCP externo nem licença de terceiros.
- HTML deve mostrar prévia estática sem JS; exportar PNG independente. Testar em tablet e distinguir Chromium headless de Safari/iPad real.
- Não criar novo plugin para cada mudança; atualizar o existente apenas quando necessário. O arquivo de manifesto do plugin não é a versão do aplicativo.
