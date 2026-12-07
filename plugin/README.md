# Ateliê & STEAM
Plugin de skills para projetos de marcenaria, engenharia DIY e STEAM: requisitos, concepção, CAD paramétrico, desenho técnico, segurança, revisão e caderno de fabricação. Funciona em qualquer assistente que carregue skills (Claude, ChatGPT/Codex ou outro); regras de execução em `references/host-agnostico.md`.

Comece com uma foto ou medidas e diga a finalidade. O motor Python fica em `skills/parametric-cad/engine/` no pacote gerado por `tools/build_plugin.py`; suas dependências não vão no pacote e são instaladas na sessão quando o host permite. Sem execução de código, as skills trabalham em modo degradado declarado. Exemplos e resultados computacionais não liberam fabricação.
