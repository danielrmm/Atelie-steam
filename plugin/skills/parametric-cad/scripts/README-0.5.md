# Componentes 0.5

Instalar/confirmar cadquery, ezdxf, numpy, shapely e matplotlib em ambiente autorizado. Exemplo testado com CadQuery 2.8.0 e ezdxf 1.4.4.

`python componentes.py pasta_saida [parametros.json]` gera três conjuntos de juntas, painel furado, par de engrenagens, STEP reimportado, desenhos PNG/SVG e DXF do painel (contornos em mm, sem trajetória CNC). `python test_componentes.py pasta_saida/testes.json` executa testes de regressão. O JSON exportado é fonte única editável. Os valores-padrão são hipotéticos, não prescrições.

- Rasgo: largura t+folga total; profundidade d; parede residual t-d. Prateleira de espessura t inserida no rasgo com folga dividida em dois lados. Rebaixo: abertura na extremidade superior; mesma convenção de folga. Junta de topo: contato plano sem usinagem. Não inclui fixadores nem valida resistência.
- Painel: retângulo com abertura circular central e quatro furos simétricos. Diâmetro dos furos e margens são exemplos, não especificação de parafuso. Validar material, tolerâncias, distância real às bordas, arruelas/cabeças e instruções do fabricante.
- Engrenagens externas retas: módulo comum, ângulo 20°, 18–80 dentes, perfil evolvente amostrado por segmentos, transição radial sem filete/trocoide. A redução z2/z1, a distância m(z1+z2)/2, a fase inicial e a relação angular são calculadas. A espessura de dente é reduzida por `thin` no círculo primitivo. Teste de sobreposição 2D em 25 posições ao longo de um passo de dente; não prova ausência de interferência contínua, resistência, contato, backlash real, desgaste ou usinabilidade. Não recomendar fabricação funcional sem geometria de raiz adequada e análise específica.
- Visualizar na conversa com SVG derivado de parâmetros; manter PNG independente como fallback. Descrever interatividade como representação geométrica/cinemática; não como simulação física. Não criar CAD sem motor real ou alegar integração MCP ainda não executada.
