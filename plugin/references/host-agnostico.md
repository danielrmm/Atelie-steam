# Execução em qualquer assistente

Estas skills rodam em qualquer assistente que carregue skills (o "host"). Os hosts diferem no que oferecem; verifique na sessão em vez de presumir.

## Caminhos
- Todo caminho citado numa skill é relativo à pasta dessa skill. Antes de executar um comando, converta-o em caminho absoluto a partir da pasta real da skill; não dependa do diretório de trabalho.
- O motor fica em `../parametric-cad/engine/` (a partir de qualquer outra skill) e o lançador em `../parametric-cad/scripts/atelie.py`.

## Capacidades a verificar
| Capacidade | Como verificar | Sem ela |
|---|---|---|
| Executar Python | `python ../parametric-cad/scripts/atelie.py --locate` | Projetar e documentar em texto; declarar que nada foi executado. |
| Dependências do motor | preflight do lançador; erro `dependência ausente` | Se o host permitir instalar pacotes, instalar `../parametric-cad/engine/requirements-observed.txt` em ambiente isolado e repetir o preflight; senão, modo degradado declarado. |
| Busca e leitura na web | ferramenta de busca do host | Pedir fontes ao usuário; não inventar referências. |
| Entrega de arquivos | mecanismo do host (anexo, link, pasta) | Informar onde os arquivos foram gerados; não prometer link. |
| Prévia de imagem na conversa | o host mostra PNG enviado | Descrever e entregar o PNG como arquivo. |
| Memória entre conversas | não presumir | Retomar pelo pacote de retomada e pelo `requirements.json`. |

## Regras
- Não use nome de ferramenta exclusiva de um host nas instruções; descreva a capacidade.
- Registre na resposta o host, o modo de execução (nativo ou degradado) e o que não pôde ser verificado.
- Instalar as dependências listadas no ambiente isolado da sessão é permitido; enviar arquivos a serviços externos ou acionar recursos pagos exige autorização explícita do usuário.
