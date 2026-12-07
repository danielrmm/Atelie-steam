# Arquitetura 0.7.2
Desenvolvimento: assistente de código (Claude Code, Codex ou outro) → GitHub → testes → publicação. Uso: pedido ao assistente com o plugin (Claude, ChatGPT ou outro host) → skills → operação JSON → motor CAD → revisão → desenhos e arquivos → Drive privado. Oficina web complementar. JSON é fonte de verdade; revisão do projeto é independente da versão do software.

- Preservar rotinas legadas e imports; refatorar só com regressão. Manifestos públicos sem metadados pessoais; original no backup privado.
- Interface local: create_project, modify_project, verify_project, export_project. Sem armazenamento concorrente persistente. Chamador recupera revisão mais recente.
- CI: regressão CAD 0.5–0.7, navegador 0.4 e CLI. Conferir execução remota, não só YAML.
- Pages: publicar app/ via Settings > Pages > Source: GitHub Actions e workflow manual. Não executa Python. Conferir URL e Safari/iPad.
- MCP: primeiro validar execução local do código versionado; escolher hospedagem, autenticação, limites de recursos e isolamento antes de expor qualquer operação. Não expor comandos arbitrários ou projetos pessoais.
- Licenciamento: sem licença de redistribuição definida. Bibliotecas não vendorizadas; revisão formal pendente.

Próximo: demonstrar criação, modificação, verificação e exportação de revisão pelo agente. Depois inventário e cortes 0.8, documentação 0.9 e consolidação 1.0.
