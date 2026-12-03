# 0.8.2f — Consolidação visual

## Objetivo e fluxo
O laboratório de representação aprovou a exploração de conceitos completos e a perspectiva com acabamento. Explodidos, detalhes, seções e fichas precisam de evolução. Adotar três linguagens complementares: conceito (croqui/IA generativa quando autorizado), visualização fiel à geometria CAD e ilustração técnica. Não tomar imagem conceitual como fonte de dimensões nem afirmar que a IA generativa é um serviço embutido no motor. Selecionar conceitos realmente diferentes, avaliar fabricação e segurança, e registrar características modeladas, visuais ou pendentes pelo `link_concept` existente.

## Operação JSON
`export_visual_guide` gera PNG independentes e relatório JSON com identidade da revisão. Não altera projeto, não sobrescreve diretório, usa `check` e `meshes` existentes. Requer as dependências do motor e VTK (ver requirements-visual.txt); em Linux sem interface, EGL/Mesa ou backend disponível. Se não houver VTK, usar `render_model` e declarar que acabamento e guia sólido não foram executados.

Argumentos: `project` (obrigatório), `materials` (opcional, mapa ID -> `{color: '#RRGGBB', finish: 'wood'|'paint'|'plain'}`; padrão visual amadeirado, não material físico), `explosion` (mapa ID -> vetor XYZ em mm, explícito, não trajetória), `part_ids` (lista de IDs, omitido gera todas as fichas), `joint` (opcional). Exemplo de `joint` em uma união ortogonal de três peças:

```json
{"parts":["A","B","C"],"plane":{"origin":[0,30,0],"u":[1,0,0],"normal":[0,-1,0]},"region":[0,0,40,40],"glue_pairs":[["A","C"],["B","C"]],"detail_depth":30,"detail_offsets":{"B":[-15,0,15],"C":[18,0,18]}}
```

`region` é o retângulo de recorte na base local (u,v) do plano; v = normal × u. `glue_pairs` são interfaces propostas explicitamente pelo projetista, não escolhidas pelo motor. Interseção planar real do CAD, triangulação e união dos polígonos para apresentação. Uma seção não prova área de contato tridimensional suficiente, nem resistência. `detail_depth` (opcional) recorta um prisma centrado no plano; com ele fornecer `detail_offsets` para o quadro separado. O desenho nunca valida trajetória física. Em explodidos, IDs são ancorados em pixels visíveis de uma máscara; peças ocultas são declaradas, não rotuladas em posição fictícia. Setas mostram projeção do deslocamento inverso, não ordem de inserção. Dividir visualizações densas; até 24 peças, no máximo 10 chamadas por margem. Revisar cada imagem antes da entrega.

Fichas: bruto informado, dimensões do perfil de extrusão, contorno, recortes, círculos e tabelas paginadas com todos os vértices e furações espaciais (entrada XYZ, eixo, diâmetro, profundidade). Coordenadas são arredondadas a 4 casas no documento; original JSON preserva valores. Não confundir extrusão longitudinal com espessura da chapa, perfil de seção com contorno de corte. Material, tolerâncias, ferramentas, especificação de fixadores e sequência construtiva continuam decisões independentes. As fichas são PNG de consulta, não moldes 1:1 nem caderno integrado. Para fabricação, usar planos de corte e verificações existentes, desenhos cotados e revisão humana. Ferragens externas não representadas pelo módulo.

## Qualidade e validação
Executar `python adapters/test_visual_guide.py` e manter regressões anteriores. Verificar correspondência do hash, legibilidade, recortes, interfaces explícitas e status preliminar. CI instala Mesa/EGL e força backend EGL por software para resolver ausência de contexto gráfico observada na versão anterior. Não confundir sucesso local com execução no ChatGPT/iPad. Próxima etapa 0.8.3: detalhes com cotas completas, manual por etapas e ferramentas, fixações e integração de materiais. Caderno integrado 0.9. Render fotorrealista posterior; preservar fallback e operação antiga.
