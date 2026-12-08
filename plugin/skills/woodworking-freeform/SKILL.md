---
name: woodworking-freeform
description: "Projete marcenaria por painéis poligonais, inclinados e com aberturas, componha peças independentes e confira os modelos CAD."
---

# Modelagem livre de marcenaria

Use quando os modelos retangulares não atendem.
- Cada peça: ID, perfil local fechado, origem XYZ, vetores `u` e `normal` unitários e ortogonais
  (v = normal × u), espessura (ou comprimento de extrusão para seções), furos circulares e recortes
  poligonais passantes contidos no perfil; concavidades representam recortes de borda.
- Seções extrudadas (ex.: peça inclinada com topos cortados em ângulo) separam espessura física de comprimento; não
  apresentar perfil de seção como contorno de corte de chapa.
- Componentes que não são madeira (rodas, pés, ferragens, lastro, motor, bateria) entram em `components` com massa
  e posição, para aparecer no CAD, na triagem e na lista de compras.
- Motor: `../parametric-cad/scripts/paineis_livres.py` (README-0.7). Validar sólidos, volumes,
  interferências, envelope e reimportação STEP pelo `run_workflow`.
- Recortes internos exigem furo de início; cantos internos vivos ficam arredondados pela lâmina.
