# Plugin agnóstico de host

## Requisito
As skills funcionam em qualquer assistente que carregue skills no formato `SKILL.md` (Claude, ChatGPT/Codex e outros), sem depender de recurso exclusivo de um deles.

1. Nenhuma skill ou referência do plugin pressupõe um host específico. Nomes de assistentes só aparecem em notas factuais sobre ferramentas de terceiros.
2. Todo caminho citado em `SKILL.md` é relativo à pasta da própria skill e existe no pacote instalado. Caminhos relativos à raiz do plugin, à raiz `skills/` ou ao checkout não são aceitos.
3. Capacidades variáveis entre hosts (execução de Python, instalação de pacotes, busca na web, entrega de arquivos, prévia de imagem, memória entre conversas) são verificadas na sessão, nunca presumidas. Na falta de uma delas, a resposta declara o modo degradado.
4. Cada host recebe o próprio manifesto (`plugin.json` com `extensions.com.openai`, `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`), todos gerados com o mesmo nome e versão por `tools/build_plugin.py`.

## Teste de aceitação
`adapters/test_host_agnostic.py`:
- constrói o pacote a partir de `plugin/` e resolve, a partir da pasta de cada skill, todo caminho entre crases em `SKILL.md` que comece por `../`, `scripts/`, `engine/` ou `references/`; todos devem existir;
- varre `plugin/skills` e `plugin/references` (`.md`, `.py`, `.json`) e recusa nomes de assistentes (ChatGPT, Codex, OpenAI, Claude, Gemini) fora da lista de exceções factuais;
- confirma os três manifestos no pacote com o mesmo `name` e `version`.

## Regra para mudanças futuras
Ao escrever skills, use "assistente" ou "host" em vez do nome de um produto. Recursos que só um host tem entram como capacidade opcional, com verificação e alternativa. Registrar o teste real em cada host antes de declarar compatibilidade.
