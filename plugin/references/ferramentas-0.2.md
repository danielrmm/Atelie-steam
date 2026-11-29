# Registro de alternativas — 29/11/2026
Preferir custo zero, formatos abertos e validação geométrica. A permissão de projetos caseiros públicos não autoriza divulgação de dados pessoais ou profissionais. Nenhum MCP externo foi conectado nesta versão. Atualize preços e termos antes de adotar.

| Recurso | Acesso/custo | Status e uso |
|---|---|---|
| CadQuery https://cadquery.readthedocs.io/en/latest/importexport.html | Open source | 2.8.0 testado com STEP reimportado e SVG HLR |
| ezdxf https://ezdxf.readthedocs.io/en/stable/ | Open source | Testado DXF 1:1 com entidades DIMENSION e auditoria |
| FreeCAD https://www.freecad.org/addons.php?lang=pt_BR | Open source desktop | TechDraw, Woodworking e MCP Bridge, candidato; não instalado |
| FreeCAD MCP https://github.com/sandraschi/freecad-mcp | Open source | CLI/servidor, candidato; não instalado |
| CADCraft https://github.com/sumonrh/CADCraft | Open source | CLI/MCP para DXF; candidato não testado |
| Onshape https://www.onshape.com/en/pricing | Web, Free não comercial, público | Modelos/drawings; API sujeita a termos/limites, não conectado |
| https://www.onshape.com/en/features/featurescript-mcp | MCP oficial | FeatureScript; verificar acesso e custo, não conectado |
| https://github.com/altendky/onshape-mcp | Comunitário | Autenticação/hosting próprios; README informa problema de conectividade ChatGPT; não conectado |
| Crafti https://crafti.com/ | Free até 3 designs; exportação 3D Pro | Manual, sem MCP verificado; não testado |
| SketchUp Free https://help.sketchup.com/en/sketchup-web/web-features | Web grátis | Não suporta extensões OpenCutList; não testado |
| Mortise https://woodworking.app/webmcp | Web gratuito beta | WebMCP, marcenaria; candidato iPad, não testado |
| WoodSketch https://github.com/FMastro/woodsketch | MIT/Apache-2.0 | JSON, CLI, MCP, fichas, planos de corte; candidato principal para marcenaria especializada |
| BenchUp https://benchup.io/ | MIT | Browser desktop ou CLI/MCP; não testado no iPad |
| Sawhorse https://github.com/sawhorse3d/sawhorse | Open source alpha | Browser e CLI/MCP compilável; candidato |
| ShopPrentice https://shopprentice.com/terms | Créditos iniciais gratuitos, não custo zero permanente | MCP remoto documentado; autenticação e custo a verificar |
| Cutlist Studio https://cutlist.studio/ | Web gratuito | Candidato para corte independente |
| LayoutBench https://layoutbench.com/ | Web gratuito | Ferramentas paramétricas especializadas |

## Protocolo de integração
1. Verificar licença, manutenção, arquitetura, formatos, unidade, endpoint/transporte e autenticação. Não inventar MCP URLs. 2. Fazer teste simples não sensível: caixa 100 x 60 x 20 mm, exportar e reimportar, conferir dimensões. 3. Executar caixa de oito painéis; exigir IDs, desenhos, peças, corte e validação. 4. Comparar legibilidade dos documentos e necessidade de trabalho manual. 5. Só incorporar servidor ao plugin após sucesso de autenticação, operação autorizada e teste na plataforma desejada. Não publicar dados do usuário por padrão.
