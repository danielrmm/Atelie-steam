# Integrações 0.3 — 29/11/2026
Priorizar custo zero para hobby. Documentação verificada; nenhuma conexão externa autenticada nem CLI executada nesta rodada. Tentativa de acesso de rede a api.github.com no executor retornou falha de resolução DNS; WoodSketch, CADCraft, BenchUp, FreeCAD e Cargo não estavam no PATH. Não instalar binários sem origem, versão e checksum verificados. Não declarar MCP conectado sem descoberta e chamada efetiva.

## WoodSketch (primeiro teste externo)
https://github.com/FMastro/woodsketch/blob/main/docs/AGENTS.md e https://github.com/FMastro/woodsketch/releases
Open source, CLI local via stdio; versão encontrada 0.1.92. Receitas JSON com units mm, origem mínima at em XYZ, Z vertical, frente -Y, size = comprimento/largura/espessura, eixos length e width. `python scripts/export_oficina.py parametros.json saida` gera receita de oito painéis; material Plywood apenas hipotético, sem operações de juntas. Conferir o schema e executar no host autorizado:
```
woodsketch-cli schema
woodsketch-cli build woodsketch-receita.json -o casinha.woodsketch
woodsketch-cli summary casinha.woodsketch
woodsketch-cli cutlist casinha.woodsketch
woodsketch-cli movement casinha.woodsketch
woodsketch-cli render casinha.woodsketch -o vista.png --view iso
woodsketch-cli buildsheets casinha.woodsketch -o montagem.html
```
Conferir `help` e sintaxe instalada antes de executar, conferir resultados com IDs e parâmetros; nenhuma receita ainda foi compilada neste motor. MCP local: `woodsketch-cli mcp`.

## Mortise (primeiro teste browser)
https://woodworking.app/webmcp e https://woodworking.app/pricing
Gratuito durante beta, não garantia permanente. WebMCP é registrado na página; não é URL de servidor MCP remoto. Usar Design in ChatGPT/Claude no editor, quando navegador e agente suportarem; sessão autenticada pelo usuário. Ler get_workflow, get_catalog e get_project primeiro; consultar schemas vivos. A API usa polegadas mesmo com exibição em mm: converter mm/25.4 e validar mapeamento de eixos (não assumir Z vertical). Consultar catálogo para chapa exata; não substituir 15 mm por 3/4 in. Se não houver material correspondente, registrar bloqueio. Adicionar peças nominalmente, ler check_design, measure, cut_list, export_cut_sheet e screenshot. Não sobrescrever projeto do usuário.

## Onshape
https://www.onshape.com/en/pricing; https://www.onshape.com/en/features/featurescript-mcp; https://github.com/altendky/onshape-mcp
Plano Free para uso pessoal não comercial e documentos públicos; não enviar dados pessoais. FeatureScript MCP oficial depende de acesso e cota API; comunitário depende de autorização e configuração. Importar STEP do gerador 0.2 manualmente quando autorizado; confirmar escala, 8 sólidos, dimensões e possibilidade de desenhos. STEP sem histórico paramétrico original. Não assumir direito de automação ou acesso gratuito ilimitado; não pedir segredos no chat.

## Alternativas
CADCraft https://cadcraft.org/cadcraft-cli: CLI/stdio para leitura, conversão e DXF; testar DXF original e reexportação com auditoria. BenchUp https://benchup.io/: CLI/stdio e web, verificar schema e formato nativo. Sawhorse https://github.com/sawhorse3d/sawhorse: CLI e MCP compilável, avaliar maturidade. Kumiki https://kumiki.build/: especializado em juntas, avaliar licença e exportação. FreeCAD/TechDraw: instalação local necessária. Nenhum foi executado.

## Benchmark obrigatório
Mesmo caso nominal (450 x 400 x 365 mm, espessura 15, teto 480 x 430, abertura 250 x 280), oito peças, área 865800 mm², volume 12987000 mm³, caixa envolvente 480 x 430 x 365. Comparar IDs, orientação, contagem, área, abertura e ausência de interferências. Comparar qualidade de vistas, explodida, ficha de corte, juntas, edição, exportação, custo e compatibilidade iPad. Status: documental, receita gerada, motor executado, verificado, integrado ao host; nunca confundir.
