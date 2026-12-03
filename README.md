# Ateliê & STEAM

Ferramenta experimental de marcenaria assistida por IA. O ChatGPT é a interface prioritária; a oficina web complementa a visualização e a edição. Prioridades: iPad, custo adicional zero, reaproveitamento de madeira. Mecânica preservada, sem expansão.

## Estrutura
- `plugin/`: código e 11 skills da versão 0.7.0, com metadados pessoais removidos. O plugin instalado permanece privado e não é atualizado automaticamente.
- `app/`: oficina estática 0.4, quatro modelos ortogonais; não contém CAD sólido livre 0.7.
- `adapters/`: interface local JSON 1.0 e testes, não MCP remoto.
- `examples/`: exemplos genéricos preliminares. `tests/`: regressões. `docs/`: documentação.

## Executar
Python 3.13, Node 22 e Chromium:
```sh
python -m pip install -r requirements-observed.txt
python tests/regression.py
python -m playwright install --with-deps chromium
python tests/regression.py --browser
python -m http.server 8000 --directory app
```
A oficina fica em http://localhost:8000. `python adapters/project_cli.py examples/create-house.json --output-root exports` cria um projeto em JSON. Consulte `adapters/README.md` para editar, validar e exportar. Não é análise estrutural nem liberação de DXF para CNC.

## Continuidade
Leia `AGENTS.md`, `ROADMAP.md` e `docs/arquitetura.md`. GitHub contém código e exemplos genéricos; projetos e estoque pessoais ficam no Drive. Não incluir credenciais, dados pessoais, fotos ou links privados. Licença de redistribuição do código próprio ainda não definida; dependências instaladas separadamente mantêm suas licenças.

GitHub Pages hospeda apenas a interface estática. Não existe servidor CAD remoto nem MCP ativo. Confirmar execução remota nos logs de Actions e usabilidade no Safari/iPad real.

## Biblioteca de referências
Versão 0.8.2c adiciona pesquisa orientada, análise, comparação e adaptação rastreável de fontes maker. Consulte `docs/referencias-0.8.2c.md`.
