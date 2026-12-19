---
name: illustrated-manual
description: "Gere o manual ilustrado de compra e montagem (estilo LEGO) a partir do CAD: projeto em escala com a criança, lista por loja, folha da madeireira com ordem de cortes, passos com peças, cola, parafusos, pintura e tarefa da criança."
---

# Manual ilustrado de compra e montagem — 0.9.4

Use depois de o CAD estar verificado e a sequência de montagem definida, quando a entrega for para quem vai **comprar**, **levar à madeireira** e **montar junto com uma criança**. O manual complementa o caderno de fabricação (0.9) e os documentos do construtor (0.9.1d); não os substitui, não libera fabricação nem uso. Leia `../parametric-cad/engine/docs/manual-ilustrado-0.9.4.md` para o formato do `spec` e as operações; o exemplo completo está em `../parametric-cad/engine/examples/mini_trailer/manual_demo.py`.

## Estrutura do documento (cinco partes)
1. **O projeto** — cena pintada em escala com boneco da estatura real da criança (`export_scene`), corte transversal mostrando como ela usa (sentada, ajoelhada, engatinhando), medidas principais e o teste de alturas. Compare cada altura do projeto com `ergonomics(estatura)` antes de propor o teste; o teste físico com fita crepe é que decide.
2. **Compras** — lista por loja (madeireira, ferragens, tintas, armarinho), com quadradinho, quantidade, especificação e preço de referência com base declarada; **folha da madeireira** gerada de `plan_cut` → `cut_sequence` → `draw_cut_sheet`, com a ordem dos cortes numerada. Mande medir a espessura real da chapa e escreva as medidas que dependem dela (ex.: largura = interno + 2 × espessura).
3. **Construir** — um passo por página, no padrão abaixo.
4. **Pintar e decorar** — plano de cores e quantidade por cor com `estimate_paint` (rendimento declarado, confira na lata); decoração sem relevo onde a criança encosta.
5. **Usar** — teste de segurança (só adulto, sem criança dentro), regras de uso, manutenção e evoluções futuras.

## Padrão de cada passo (estilo LEGO)
- Número grande, título curto, **quadro de peças** com miniatura, código, medida e origem (chapa/sarrafo); parafusos por tipo com quantidade contada das vistas; ferramentas.
- **Duas vistas** quando houver união: *encaixar* (peça nova afastada com `move`, seta, cola em amarelo) e *fixar* (parafusos em vermelho, na posição real). Use `subassembly` quando a peça é trabalhada na bancada, fora do conjunto.
- **Números**: cada número do texto tem a mesma marca na imagem (`marks`); a revisão bloqueia divergência. Sem marca, use marcadores.
- **Cotas discretas** (`dims`) só das medidas que a pessoa usa naquele passo; etiquetas com código (e medida quando útil).
- Texto curto: 2 a 4 ações, sempre em mm. Linha de parafusos no meio do sarrafo; espaçamento e margem das pontas maiores que o recuo das peças de apoio.
- Quadros: **ESPERE** (cola, selante, tinta), **TAREFA DA CRIANÇA** em todos os passos (ou "observa de longe" quando só o adulto trabalha, conforme a avaliação por tarefa 0.9.2) e **CONFIRA** verificável.

## Verificações automáticas (não pule)
- `review_illustrated_manual`: cada peça entra uma única vez; campos obrigatórios; números do texto × marcas da imagem; origem declarada de cada peça.
- `check_screws` (dentro de `export_illustrated_manual`): cada parafuso começa numa superfície e a ponta termina dentro da madeira. Ponta exposta bloqueia a exportação; corrija posição ou comprimento.
- Revise as páginas renderizadas (incluindo zoom de etiquetas e cotas) e a leitura no celular antes de entregar.

## Lições que viraram regra (projeto mini trailer)
- Compare o interior com a **altura sentada (~0,54 × estatura) + 80 mm**; não pressuponha criança **ajoelhada dentro** (~0,725 × estatura) sem conferir. O balcão visto de fora corresponde ao **cotovelo ajoelhado (~0,38 × estatura) medido do chão**.
- Nada rígido na altura da cabeça de quem brinca do lado de fora (ex.: toldo de compensado sobre balcão baixo): use tecido macio ou retire.
- Proteja com fita crepe **todas** as faixas que vão receber cola antes de pintar por dentro, inclusive no piso.
- Marcas de furação que começam "a X mm das pontas" precisam respeitar o recuo dos sarrafos de apoio.
- Nomes de peças sem ambiguidade comercial (não chame sarrafo de "cantoneira").
- Uniões que podem mudar no futuro (base trocável, rodas depois) só com parafuso, sem cola.
- Inclua consumíveis esquecidos (fita crepe, massa para cabeças de parafuso, álcool, linha) e uma lista "o que já tenho" de ferramentas.
- Peças macias presas por velcro que solta ao puxar; nada de cordões ou argolas.

## Entrega
PDF (uma página por passo, 1080 px de largura, legível no celular), PNG de cada página, miniaturas e vistas, `manifesto.json` com hash da revisão e total de parafusos; GIF opcional com a sequência encaixar/fixar. Apresente PNG/PDF diretamente (0.9.3). Status sempre preliminar até ensaio e validação física.
