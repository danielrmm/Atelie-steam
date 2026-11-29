# Ferragens — incremento 0.8.2b

## Escopo e aceitação
A partir das lições dos testes práticos, o agente deve explicar como conectar, sem presumir experiência ou ferramentas. Este incremento preserva os sarrafos 0.8.2, inclui furos espaciais no CAD da madeira, gera envelopes separados das ferragens compradas, verifica encaixes nominais e produz guia ilustrado. Aceitar somente se o motor rejeitar furos fora da peça, engajamento incompatível, revisões antigas, colisões não previstas e IDs duplicados; se STEP reimportar todos os sólidos válidos; e se o plano de corte continuar limitado à madeira.

O parafuso é um cilindro de haste e cabeça, sem ponta ou rosca; o pré-furo é explícito e cego com reserva de material. O volume anular da rosca é a única sobreposição permitida. A cavilha é um cilindro com dois alojamentos cegos explícitos. A cantoneira é um perfil L, sem furação ou especificação comercial. Essas três representações não demonstram resistência. O registro de ferragens tem hash da revisão, origem e BOM de compra; armazenar com o projeto. Perfis DXF não incluem furos espaciais. O STEP combinado preserva o engajamento intencional, não usar como certificação de interferência zero global.

## Fluxo
1. Medir material e selecionar técnica e ferragem real; declarar ferramentas e pendências.
2. Criar registro explícito e executar `model_hardware`; conferir resultados e furos.
3. Recalcular contatos e plano de corte para o projeto de madeira atualizado.
4. Exportar madeira, ferragens, guia; auditoria de identidade com hardware_required=True.
5. Conferir fixação, montagem a seco, estabilidade e segurança; não fabricar sem validar materiais, catálogo, espessuras e amostra.

Testar com `python adapters/test_hardware.py` e `python examples/hardware_demo.py pasta_nova`. Não pressupor grampos disponíveis. Próximo: ficha individual com coordenadas e detalhes de usinagem e manual de montagem; dimensionamento de ferragens comerciais e escareamentos ainda pendentes.
