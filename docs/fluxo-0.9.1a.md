# 0.9.1a — Controle de entrada, execução nativa e maturidade

Incremento do ciclo corretivo de construtibilidade. Substitui, no fluxo de agente para projeto detalhado, a chamada direta de criação/modificação/exportação por uma porta de entrada com requisitos e evidência de execução. As 33 operações anteriores continuam disponíveis para exploração, cálculos e testes; nenhum schema CAD foi substituído. Não há autenticação da conversa, serviço remoto, aprovação estrutural ou desbloqueio automático de fabricação.

## 1. Entrada conversacional

Antes de modelar em detalhe, reutilizar dados fornecidos no projeto e confirmar somente lacunas bloqueantes. Exploração de ideias e desenhos conceituais permanece livre. Classificação interna, não normativa:

- A: miniatura/objeto de mesa, sem suporte intencional de carga humana;
- B: objeto de chão/móvel, inclusive assentos e móveis que precisam de avaliação de cargas/estabilidade;
- C: estrutura destinada a ser ocupada ou escalada. Não se deve classificar uma estrutura apenas porque é chamada de brinquedo. Mau uso previsível deve ser analisado também nas classes A/B.

Apresentar ao usuário o conceito e o envelope máximo XYZ em mm, o modo de uso, consequências estimadas de escala (massa quando calculável com densidade/material, instalação, transporte, ferramentas, prazo) e pedir confirmação explícita. Não inventar confirmação, material, preço ou medidas. Para a classe C, confirmar ergonomia e uso, registrar casos de carga humana e condições de apoio/instalação. Se uso exigirá ancoragem, obter tipo de apoio/parede; se faltam dados, discutir alternativa, não presumir capacidade. Orçamento/prazo podem ficar pendentes sem impedir modelagem; se relevantes para uma decisão, obter antes dela. Idade/altura/alcance do usuário conforme necessidade, sem identificação pessoal desnecessária.

## 2. Contrato do registro de requisitos

`brief`: `project_id` igual ao CAD, `class_choice` e `fields`. Cada campo contém `status`, `value`, `basis`. Estados: `confirmed`, `measured`, `assumption`, `pending`, `not_applicable`. Nos dois últimos, value nulo e basis com motivo/pergunta; nos demais, valor explícito e origem/fundamento. Não marcar `confirmed` com base em inferência do agente. Dimensões, ferramentas, usuários e suporte não podem ser hipóteses não confirmadas para modelagem detalhada. Registre ferramentas ausentes nas observações/contexto, sem inferir que existem.

Campos básicos: `purpose`, `users` (lista de perfis), `environment`, `tools` (lista), `experience` (`beginner`, `intermediate`, `advanced`), `dimensions_mm` ([X,Y,Z] máximos externos, orientação definida na conversa), `use` (seis flags booleanas), `support`, `location`. `budget`, `deadline`, `ergonomics`, `loads` são contextuais. Carga humana pede `loads`; classe C e ajuste ergonômico pedem `ergonomics` confirmado. `use` precisa estar confirmado ou medido. Exemplo de forma (dados fictícios; não reutilizar como medidas reais):

```json
{"project_id":"AMOSTRA","class_choice":{"value":"A","confirmed_by_user":true,"evidence":"Confirmação simulada em teste"},"fields":{"purpose":{"status":"confirmed","value":"Amostra","basis":"Teste"},"users":{"status":"confirmed","value":["Adulto"],"basis":"Teste"},"environment":{"status":"confirmed","value":"Interno","basis":"Teste"},"tools":{"status":"confirmed","value":["serra"],"basis":"Teste"},"experience":{"status":"confirmed","value":"beginner","basis":"Teste"},"dimensions_mm":{"status":"confirmed","value":[200,200,200],"basis":"Envelope confirmado em teste"},"use":{"status":"confirmed","value":{"occupiable":false,"intended_climbing":false,"human_load":false,"child_use":false,"ergonomic_fit":false,"anchored":false},"basis":"Teste"},"support":{"status":"confirmed","value":"Mesa firme","basis":"Teste"},"location":{"status":"confirmed","value":"Brasil","basis":"Teste"}}}
```

## 3. Executar de verdade

No checkout: `python adapters/workflow.py requisicao.json --output-root pasta_nova`. No plugin: localizar a pasta da skill `parametric-cad`, usar `engine/adapters/workflow.py` com caminhos reais. A entrada é independente de CAD (stdlib). Se o agente não conseguir acessar o arquivo/executar Python, não declare preflight ou CLI executados. Exponha exatamente o obstáculo; modo degradado explícito para qualquer material alternativo, na capa e na resposta. Não apresentar fallback como caderno normal, nem gerar a capa de um caderno inexistente. Se outro ambiente de execução for permitido, testar e registrar a execução nesse ambiente.

Requisições JSON:

- `{"operation":"validate_brief","arguments":{"brief":<objeto>}}` retorna `ready_for_detailed_model`, `issues`, `questions`, hipóteses e opcionais pendentes. A chamada em si pode funcionar mesmo se o brief não estiver completo; ler o campo de decisão.
- `{"operation":"preflight","arguments":{"mode":"cad","timeout":60}}` testa criação e exportação STEP/DXF nativas com peça sintética, em diretório temporário. `mode:"book"` acrescenta smoke independente do caderno (mais custoso). Não afirmar que a execução em outro host está disponível.
- `{"operation":"run_workflow","arguments":{"brief":<objeto>,"request":{"operation":"create_project","arguments":<argumentos da CLI existente>},"timeout":180}}` aceita também `modify_project` e `export_fabrication_book`. Faz preflight CAD real e chama a operação original em subprocesso. Para caderno, a operação real testa a pilha de render/PDF sem gerar um segundo caderno antes; verifica auditoria e presença de PDF/manifesto. Rejeita projeto de outro ID, envelope excedido ou verificação inválida. A chamada de baixo nível não substitui o fluxo de entrada.

Cada execução possui diretório próprio, `brief.json`, `workflow-report.json`, requisições, stdout/stderr e `outputs/` quando há saídas. Hashes do brief/projeto, requisição, stdout e arquivos do motor, código de retorno e tempo permitem reconstruir a procedência local; não são assinatura digital ou garantia contra adulteração maliciosa. Preflight usa arquivos descartáveis e preserva o resumo de evidências. Estados `preflight_running` / `native_running` significam execução incompleta. Falhas de dependência/importação, processo ausente, JSON inválido e timeout não viram sucesso; preservar relatório. Não enviar dados pessoais ao GitHub.

## 4. Maturidade e revisão

M0 ideia/requisitos não resolvidos; M1 requisitos de entrada resolvidos para modelagem; M2 geometria da revisão validada pela CLI e dentro do envelope. Um caderno íntegro pode continuar M2. M3 decisões construtivas, M4 documentação executiva, M5 verificações técnicas, M6 protótipo avaliado serão desenvolvidos/avaliados em etapas posteriores; não atribuir esses estados automaticamente neste incremento. `fabrication_released` permanece falso. M2 não prova carga, fixação, montagem, resistência, segurança nem material comercial.

`modify_project` mantém o controle de revisão anterior e registra IDs adicionados/removidos, campos alterados, alteração de parâmetros e hashes anterior/novo. Não inventar histórico anterior ao par de revisões disponível. Registros do fluxo ficam separados do PDF 0.9; inclusão editorial no caderno/anexo técnico será feita na 0.9.1d.

## 5. Testes

`python adapters/test_workflow.py`: classificação, confirmação, envelope, carga humana, ergonomia, ferramentas, estados, identidade e revisão, execução real CAD e falhas simuladas (arquivo/depêndencia ausente, saída inválida e timeout). `test_project_cli.py` verifica regressão da interface antiga. Regressão CI inclui novo teste. Um ensaio de caderno precisa ser avaliado separadamente e o host real ainda precisa de confirmação. Não ampliar o escopo para ferragens, resistência ou segurança neste incremento.
