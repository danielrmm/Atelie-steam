# Compatibilidade com o Claude — empacotamento

## Requisito
O pacote gerado por `tools/build_plugin.py` deve ser instalável no Claude (claude.ai, desktop e Claude Code) sem edição manual, mantendo a compatibilidade com o pacote atual.

- O Claude lê o manifesto em `.claude-plugin/plugin.json`, na raiz do zip. O `plugin.json` da raiz e o `.codex-plugin/plugin.json` continuam no pacote.
- O manifesto do Claude usa o mesmo `name` (`atelie-steam`), descrição e autor do manifesto de origem; a versão é a passada em `--version`.
- Se o plugin de origem não tiver `.claude-plugin/plugin.json`, o empacotamento usa o manifesto canônico de `plugin/.claude-plugin/plugin.json` deste repositório.
- Nenhum diretório `bin/` na raiz do pacote: ele impede a instalação no claude.ai.

## Teste de aceitação
`adapters/test_corrective_cycle.py::test_package_has_claude_manifest`: constrói o pacote a partir de `plugin/`, confirma `.claude-plugin/plugin.json` na raiz do zip com `name` igual ao de origem e `version` igual à solicitada, e a ausência de `bin/` na raiz.

## Instalação para teste
1. `python tools/build_plugin.py --base-plugin plugin --output <fora-do-repo>/atelie-steam.zip --version <versão>`
2. claude.ai ou app desktop: **Customize > Plugins > Add > Upload plugin**, selecionar o zip.
3. Claude Code: `claude --plugin-dir <pasta-descompactada>`.

## Limites
- As dependências Python (`requirements-observed.txt`) não vão no pacote; em sessões na nuvem do Claude precisam ser instaladas por pip a cada sessão.
- Partes das skills ainda citam o ChatGPT como interface principal. Comportamento no Claude depende de teste real de host, ainda não registrado.
