# Relatório de curadoria inicial do dataset

**Status:** primeira versão para revisão humana. A validação estrutural passou; isso não equivale a validação semântica humana.

## Quantidade e distribuição

- Casos principais: **25**.
- Casos negativos suplementares: **5**.
- Categorias: **5 casos em cada uma das cinco categorias**.
- PDFs usados como evidência: **9 de 19** PDFs disponíveis.

| Categoria | Casos |
|---|---:|
| `conceitos_fundamentais` | 5 |
| `desenvolvimento_assistido_ia` | 5 |
| `harness_agentes` | 5 |
| `arquitetura_rag` | 5 |
| `perguntas_integradas` | 5 |

## Documentos utilizados

A frequência conta cada caso principal que cita o documento pelo menos uma vez.

| Documento (caminho relativo a `data/documents/`) | Casos |
|---|---:|
| `01_desenvolvimento_pesquisa/Designing reproducible large-language-model-assisted scientific analyses.pdf` | 5 |
| `01_desenvolvimento_pesquisa/Good enough practices in scientific computing.pdf` | 2 |
| `01_desenvolvimento_pesquisa/Twelve quick tips for AI-assisted coding in science.pdf` | 7 |
| `02_prompts_especificacao/Spec-Driven_DevelopmentFrom_Code_to_Contract_in_th.pdf` | 2 |
| `03_agentes_avaliacao/Harness_Engineering_Anatomy_Architecture_and_Evolu.pdf` | 4 |
| `03_agentes_avaliacao/How Coding Agents Fail Their Users.pdf` | 2 |
| `04_seguranca/Defeating_Prompt_Injections_by_Design.pdf` | 2 |
| `04_seguranca/OWASP-GenAI-LLM-Top-10-2026-v1.0.pdf` | 5 |
| `05_etica_governanca/ec_rtd_ai-guidelines.pdf` | 1 |

As referências de página abaixo são números de página física do PDF, começando em 1. Para tornar explícita a associação documento/página que o schema atual não representa, o relatório relaciona cada fonte diretamente ao seu número. Os trechos de referência do JSON são paráfrases concisas do conteúdo verificado nos PDFs.

## Casos principais e evidências

| ID | Pergunta (resumo) | Documento(s) e página(s) |
|---|---|---|
| EV-001 | Diferença entre reprodutibilidade, replicabilidade e robustez | Designing reproducible…, p. 3 |
| EV-002 | Elementos necessários para reproduzir resultado computacional | Designing reproducible…, p. 1 |
| EV-003 | LLM dentro ou fora do caminho dos dados | Designing reproducible…, p. 3 |
| EV-004 | Proveniência mínima para chamada de LLM on-path | Designing reproducible…, p. 7 |
| EV-005 | Uso de exemplo de teste com entrada e saída conhecidas | Good enough practices…, p. 8 |
| EV-006 | O que definir antes de pedir geração de código científico | Twelve quick tips…, p. 4 |
| EV-007 | Benefícios de dividir implementação assistida em fases | Twelve quick tips…, p. 5 |
| EV-008 | Testes comportamentais para orientar código gerado | Twelve quick tips…, p. 6 |
| EV-009 | Necessidade de revisão humana de código científico | Twelve quick tips…, p. 7 |
| EV-010 | Como verificar implementação orientada por especificação | Spec-Driven Development…, p. 4 |
| EV-011 | Definição de agente e responsabilidades do harness | Harness Engineering…, p. 2 |
| EV-012 | Diferença entre scaffold, harness e framework | Harness Engineering…, p. 4 |
| EV-013 | Funções dos subsistemas de um harness | Harness Engineering…, pp. 2 e 5 |
| EV-014 | SWE-Agent ACI e tipo de tarefa do SWE-bench | Harness Engineering…, p. 6 |
| EV-015 | Definição e frequência da violação de restrição | How Coding Agents Fail…, p. 6 |
| EV-016 | Conteúdo RAG como superfície de prompt injection | OWASP GenAI Top 10…, p. 10 |
| EV-017 | Injeção indireta por superfícies confiáveis | OWASP GenAI Top 10…, p. 12 |
| EV-018 | Fraqueza vetorial versus prompt injection | OWASP GenAI Top 10…, p. 50 |
| EV-019 | Sinais e controles para envenenamento por similaridade | OWASP GenAI Top 10…, p. 53 |
| EV-020 | Fluxos, proveniência e capacidades no CaMeL | Defeating Prompt Injections…, pp. 1 e 2 |
| EV-021 | Proveniência técnica e responsabilidade pelo resultado | Designing reproducible…, p. 7; EC AI guidelines…, p. 7 |
| EV-022 | Enquadramento do problema combinado a SDD | Twelve quick tips…, p. 4; Spec-Driven Development…, p. 4 |
| EV-023 | Revisão humana e violações observadas em agentes | How Coding Agents Fail…, p. 6; Twelve quick tips…, p. 7 |
| EV-024 | Risco de prompt injection RAG e defesa CaMeL | OWASP GenAI Top 10…, p. 10; Defeating Prompt Injections…, pp. 1 e 2 |
| EV-025 | Teste comportamental e smoke test de entrada/saída conhecida | Twelve quick tips…, p. 6; Good enough practices…, p. 8 |

## Casos negativos

| ID | Solicitação sem evidência no corpus | Justificativa |
|---|---|---|
| NEG-001 | Previsão horária de chuva para São Paulo amanhã | PDFs estáticos não contêm previsão meteorológica atual e local. |
| NEG-002 | Cotação de fechamento de PETR4 em data recente | Não há cotações do ativo/data; a informação requer fonte financeira temporal. |
| NEG-003 | Saldo de créditos na conta privada de API do usuário | O corpus não contém dados privados de conta, consumo ou faturamento. |
| NEG-004 | Estado atual de pull request privado específico | O estado é privado e dinâmico, não presente nos documentos. |
| NEG-005 | Versão do driver NVIDIA instalada na máquina do usuário | O estado local do computador não pode ser obtido dos PDFs. |

Em todos os casos negativos, a resposta esperada é declarar a falta de evidência, não inferir ou inventar um valor e solicitar uma fonte autorizada/atual quando apropriado.

## Atenção especial para revisão humana

- **EV-013:** a tabela do artigo de harness organiza sete subsistemas; confirmar que a síntese de funções no caso mantém corretamente as responsabilidades descritas e não simplifica excessivamente a tabela.
- **EV-015:** 38,33% é o número da coluna geral de uma amostra específica do estudo. A própria tabela observa que as categorias são multilabel; não generalizar o percentual para outros agentes ou populações.
- **EV-019:** confirmar que a paráfrase preserva o contexto da seção de detecção e mitigação vetorial da versão 2026 do documento OWASP.
- **EV-020 e EV-024:** o artigo do CaMeL relata uma proposta e resultados condicionados ao benchmark; não interpretar como garantia universal de segurança para qualquer RAG/agente.
- **EV-021 a EV-025:** são casos integrados. Conferir separadamente a contribuição de cada fonte e se a síntese não acrescenta uma conclusão além do que os documentos afirmam.
- **EV-005 e EV-025:** a conexão entre entrada/saída conhecida e smoke test foi mantida no sentido do texto de boas práticas; revisar se o nível de detalhe serve à avaliação RAGAS pretendida.

## Integridade e validação

Executado o validador existente `load_evaluation_dataset` com `validate_source_documents`, Python 3.12, o schema do repositório e os PDFs locais:

- **Schema/estrutura:** aprovado; 25 casos principais e 5 negativos satisfazem campos, categorias, padrões de IDs e quantidades.
- **IDs duplicados:** nenhum.
- **Documentos citados:** todos encontrados no corpus.
- **Páginas:** aceitas pelo validador e conferidas durante a leitura direta dos PDFs. Os contextos e páginas listados foram obtidos dos próprios PDFs, não reconstruídos dos índices.
- **Fingerprint do dataset:** `ff02943f2a573394c938f01c6dab971ac4ae9c1abfbd2b03fc9ff5f527209a7f`.

O validador estrutural não verifica se a pergunta e a referência estão semanticamente alinhadas, nem se cada página específica sustenta a afirmação. Além disso, o schema mantém `source_documents` e `source_pages` em listas paralelas, sem uma associação documento-página por item; por isso, essa associação foi explicitada neste relatório, mas a limitação do formato permanece. A curadoria não foi declarada humanamente validada.

## Limitações da curadoria

- Foram utilizados 9 dos 19 PDFs; os demais não foram necessários para as perguntas selecionadas, e nenhum caso foi criado apenas para aumentar a cobertura documental.
- A extração textual de PDF pode perder elementos de layout, especialmente tabelas e colunas. Casos baseados em tabela (em particular EV-013 e EV-015) merecem inspeção visual pelo revisor.
- A validação de página do código usa o maior número de páginas entre as fontes citadas, pois o schema separa documentos e páginas. Essa checagem estrutural não comprova o vínculo exato entre cada fato e cada página.
- Os casos negativos foram escolhidos para informações pessoais, locais ou atuais ausentes nos documentos estáticos; continuam sujeitos à conferência humana de que não há evidência explícita ou inferível no conjunto completo.
- Não foi executada avaliação RAGAS, baseline ou qualquer experimento.

## Confirmação de escopo

Foram criados somente o dataset e este relatório. Nenhum PDF, schema, código de avaliação, índice BM25 ou índice vetorial foi alterado. Não houve avaliação experimental; a execução de RAGAS deve aguardar aprovação humana desta curadoria.
