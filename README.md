# Ateliê & STEAM

Ferramenta experimental de marcenaria assistida por IA. A interface é qualquer assistente que carregue o plugin (Claude, ChatGPT/Codex ou outro), sem dependência de recurso exclusivo de um host; a oficina web complementa a visualização e a edição. Prioridades: iPad, custo adicional zero, reaproveitamento de madeira. Mecânica preservada, sem expansão.

## Estrutura
- `plugin/`: skills e manifesto de referência, com metadados pessoais removidos. `tools/build_plugin.py` incorpora o motor canônico ao pacote; o plugin privado é atualizado separadamente.
- `app/`: oficina estática 0.4, quatro modelos ortogonais; não contém CAD sólido livre 0.7.
- `adapters/`: interface local JSON 1.0 e testes, não MCP remoto.
- `examples/`: exemplos genéricos preliminares. `tests/`: regressões. `docs/`: documentação.

## Executar
Python 3.12/3.13; Node 22 e Chromium para testes opcionais da oficina web. Usar ambiente isolado:
```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements-observed.txt -r requirements-visual.txt
.venv/bin/python tests/regression.py
.venv/bin/python -m playwright install --with-deps chromium
.venv/bin/python tests/regression.py --browser
.venv/bin/python -m http.server 8000 --directory app
```
A oficina fica em http://localhost:8000. `python adapters/project_cli.py examples/create-house.json --output-root exports` cria um projeto em JSON. Consulte `adapters/README.md` para editar, validar e exportar. Não é análise estrutural nem liberação de DXF para CNC.

## Continuidade
Leia `AGENTS.md`, `ROADMAP.md` e `docs/arquitetura.md`. GitHub contém código e exemplos genéricos; projetos e estoque pessoais ficam no Drive. Não incluir credenciais, dados pessoais, fotos ou links privados. Licença de redistribuição do código próprio ainda não definida; dependências instaladas separadamente mantêm suas licenças.

GitHub Pages hospeda apenas a interface estática. Não existe servidor CAD remoto nem MCP ativo. Confirmar execução remota nos logs de Actions e usabilidade no Safari/iPad real.

## Biblioteca de referências
Versão 0.8.2c adiciona pesquisa orientada, análise, comparação e adaptação rastreável de fontes maker. Consulte `docs/referencias-0.8.2c.md`.

## Ciclo corretivo 0.9.1e.1
`python adapters/corrective_demo.py exports/ciclo --documents` cria e modifica uma miniatura sintética pelo lançador, reexecuta as análises das duas revisões e gera documentos com alterações e pendências. O teto inicialmente separado por 1 mm passa a apoiar nas laterais; quatro contatos recebem propostas de colagem. Materiais/espessuras e ensaios permanecem pendentes. Não é projeto pessoal nem plano liberado.

`review_corrective_cycle` é operação do `workflow.py`; a comparação preserva cargas, densidades e apoios. `export_builder_documents` aceita `evidence_context` e `corrective_previous` para recalcular e incorporar o comparativo. Consulte `docs/plano-0.9.1e1.md`.

Empacotamento: `python tools/build_plugin.py --base-plugin <plugin-atual-verificado> --output <arquivo-fora-do-plugin.zip> --version 0.9.3`. Preserva metadados e conjunto de skills da origem; inclui `.claude-plugin/plugin.json` para instalação no Claude; incorpora `adapters`, `docs`, `tests` e exemplos canônicos. O pacote executa tanto no layout instalado como no checkout. Não incorpora dependências Python, dados pessoais nem projetos de fabricação.

## Claude
O pacote gerado instala no Claude em **Customize > Plugins > Add > Upload plugin** (claude.ai ou app desktop) ou com `claude --plugin-dir` no Claude Code. Requisito, teste de aceitação e limites em `docs/claude-plugin.md`.
