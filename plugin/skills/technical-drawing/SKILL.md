---
name: technical-drawing
description: "Gere desenhos técnicos, vistas ortogonais, cotas, detalhes construtivos, explodidos e manuais de montagem coerentes com a geometria."
---

# Desenho técnico e manuais

Leia `../../references/regras-comuns.md`. Todo desenho deriva da revisão CAD; imagem conceitual ou
generativa nunca é desenho de fabricação.

## Produtos de fabricação (`export_builder_documents`)
- **Caderno do construtor**, escrito para um adulto iniciante:
  1. "Antes de começar": pendências agrupadas em *antes de comprar*, *antes de cortar* e *antes de usar*,
     com caixas de seleção (máx. ~15 linhas; o detalhe vai para o anexo);
  2. compras e ferramentas (sem preços ou tempos inventados; faixas com base declarada);
  3. **corte**: passos numerados do plano de corte, com o texto da ferramenta declarada (tico-tico,
     circular, bancada, serrote) ou como lista para a madeireira quando `cut_by=supplier`; medida, lado
     do desperdício, afastamento da régua-guia (`guide_offset_mm` medido na serra do usuário) e furo de
     início dos recortes;
  4. **folhas de traçagem**: cada peça cotada a partir de bordas de referência (base e frente), cotas
     arredondadas a 0,5 mm, posição de recortes e furos, face visível;
  5. montagem por etapas: peças novas em verde, duas vistas, instrução e conferência; o papel do adulto
     dito uma vez, não repetido em cada etapa;
  6. esquema de junta só quando gerado da geometria real; sem esquema genérico enganoso (ex.: junta em
     L numa cumeeira inclinada).
- **Anexo técnico** legível: tabelas de massa, casos de carga, margens e forças críticas por sentido,
  esquema lateral com centro de massa; títulos em português. JSON bruto só em `99-dados`.
- **Moldes A4** para curvas e detalhes (`template_ids`/`template_regions`); peças com contorno curvo
  (rodas, arcos) entram sozinhas e a folha de traçagem manda traçar pelo molde. Retas vão cotadas.
  Gabaritos de ângulo (`gabaritos/gabarito-angulo-<θ>.pdf`) só para quinas reais não ortogonais,
  nunca para os segmentos de uma curva.
  Imprimir a 100% e conferir 100 mm (moldes: também 50 mm na vertical).
- **Trilha da criança** (`family=true`): `trilha-da-crianca.pdf`, sessões com objetivo, pergunta, materiais,
  atividade, segurança, registro e dados reais do projeto (medidas, ângulos, forças). Proposta livre, sem
  alinhamento curricular declarado; nunca inclui corte, furação ou ensaio do objeto real pela criança.

## Guia passo a passo (`export_step_guide`)
Para projetos ou partes sem peças modeladas. Estrutura e regras em
`../../references/documentacao-passo-a-passo.md`; gera `guia.pdf`, `guia.md` e `guia.json` com imagens
copiadas. Avisos de `validate_guide` (passo sem imagem, sem conferência, circuito sem esquema) são
resolvidos ou ditos ao usuário.

## Regras de desenho
- Projeção explícita, unidades, revisão, escala ou "sem escala", IDs iguais aos do CAD e da BOM.
- Perfis inclinados: seção com ângulo e espessura normal; distinguir seção de contorno de corte.
- DXF com contornos fechados em mm, separado de anotações; DXF cotado não é programa CNC.
- Renderizar e revisar cada página (enquadramento, sobreposição de texto, cotas, oclusão) antes de
  entregar; corrigir e renderizar de novo.
- Entrega conforme `../../references/entrega-ipad.md`.
