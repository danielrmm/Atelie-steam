# Documentação passo a passo — princípios

Vale para qualquer projeto: marcenaria, circuito, costura, papelão, jardim, reparo da casa, oficina.
Referências de formato: comunidades maker como Instructables (instructables.com) e Manual Maker
(manualmaker.com). Usamos o formato, não o conteúdo: nada é copiado dessas páginas.

## Estrutura
1. Título que diz o que se faz; resumo de uma ou duas frases; categoria, dificuldade e tempo com base.
2. Materiais e ferramentas logo depois da introdução, separados em materiais, componentes, ferramentas,
   consumíveis e proteção, com quantidade quando conhecida.
3. Segurança antes dos passos, específica do projeto (pilha tipo moeda, lâmina, calor, poeira).
4. Muitos passos curtos em vez de poucos longos. Cada passo: título com verbo, texto curto, imagem do
   processo (não só do resultado), uma conferência ("Confira: …") e, se houver, a tarefa da criança.
5. Encerramento: uso, cuidados, manutenção e o que melhorar numa próxima versão.
6. Fontes e referências com link.

## Regras do Ateliê
- Fotos do meio do processo valem mais que fotos do objeto pronto; antes e depois em cada passo quando
  possível. Sem foto ainda, usar uma vista do projeto e marcar o passo para fotografar.
- Circuitos sempre com esquema elétrico; foto da montagem não substitui o esquema.
- Medidas vêm do projeto ou de medição declarada; o guia não inventa medida, tempo, preço nem teste.
- Ação exclusiva do adulto (cortar, furar, soldar, cola quente, tomada, solvente, ensaio de carga) nunca
  aparece como tarefa da criança; `validate_guide` recusa.
- Linguagem de oficina: frase completa, sem abreviação de chat, número com unidade.

## Como o plugin usa
- Projeto com peças de chapa, tábua ou sarrafo modeladas: caderno do construtor
  (`export_builder_documents`).
- Projeto sem CAD de peças (circuito, costura, papelão, horta, reparo) ou partes assim de um projeto
  maior: `export_step_guide` gera `guia.pdf`, `guia.md` (pronto para publicar numa comunidade) e
  `guia.json`, copiando as imagens para `imagens/`.
- Durante a execução, o mesmo formato serve como diário: fotos e ajustes reais entram no guia e viram a
  versão revisada do projeto.
