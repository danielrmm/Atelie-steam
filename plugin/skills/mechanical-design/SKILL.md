---
name: mechanical-design
description: "Projete e revise mecanismos educativos e de engenharia DIY: engrenagens externas, eixos, polias, manivelas, folgas e relações de movimento."
---
# Mecanismos
1. Defina função, graus de liberdade, potência, torque, velocidade, material, condições de uso, apoios e interfaces. Se dados faltam, restrinja a demonstração cinemática.
2. Para engrenagens externas de mesmo módulo m e ângulo de pressão, calcule diâmetros primitivos d=m*z, distância entre centros a=(d1+d2)/2, razão de redução z2/z1 e rotação de saída com sinal oposto. Declare unidades. Círculo primitivo não é contorno de dente. Para correções de perfil e outras geometrias use método especializado.
3. Para perfil evolvente aproximado, consulte `../parametric-cad/scripts/README-0.5.md` e execute `../parametric-cad/scripts/componentes.py` se houver dependências. Verifique geometria e interferência em posições amostradas; não inferir ausência de colisão contínua, capacidade de carga, durabilidade ou rendimento. Confirmar geometria de raiz e tolerâncias antes de fabricação. Não chamar uma representação SVG de simulação dinâmica.
4. Modele eixos, mancais, espaçadores, suportes, fixação axial e proteção de partes móveis apenas com requisitos suficientes. Para atividade infantil usar baixa energia, operação pelo adulto ou proteção contra pinçamento; peças pequenas podem ser risco. Evitar motor em protótipo aberto. Aplicar safety-assessment.
5. Entregar parâmetros, desenho cotado, CAD se executado, lista de componentes e ensaio previsto. Preferir interface na conversa e prévias estáticas. Documentar hipóteses e portão de segurança. Não alegar conformidade normativa ou teste físico sem evidência.
