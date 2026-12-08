# ACCEPTANCE_CRITERIA.md

# Critérios de Aceitação — DevIABot

## 1. Objetivo

Este documento estabelece condições verificáveis para determinar se os componentes e funcionalidades do DevIABot foram implementados corretamente.

Os critérios complementam os requisitos de `docs/specs/project_spec.md`, as especificações técnicas e os critérios específicos de `docs/specs/rag_spec.md` e `docs/specs/spec_evaluation.md`.

A conclusão de uma funcionalidade deverá ser baseada em evidências de implementação e testes, não apenas na existência de código.

## 2. Estados de validação

Cada critério deverá possuir um dos seguintes estados:

- **Pendente:** ainda não implementado ou validado.
- **Em implementação:** desenvolvimento em andamento.
- **Aprovado:** condição atendida e evidenciada por teste ou inspeção.
- **Reprovado:** condição não atendida.
- **Bloqueado:** depende de decisão ou componente externo ainda indisponível.

Os resultados deverão ser atualizados durante o desenvolvimento.

## 3. Ambiente e estrutura

| ID | Critério | Condição de aprovação |
|---|---|---|
| AC-01 | Ambiente Python | O projeto funciona com Python 3.12 em ambiente virtual. |
| AC-02 | Instalação | As dependências podem ser instaladas a partir de `requirements.txt`. |
| AC-03 | Configuração | A aplicação carrega as configurações de `config/settings.yaml`. |
| AC-04 | Credenciais | As chaves são obtidas por variáveis de ambiente e não estão versionadas. |
| AC-05 | Estrutura modular | Os módulos possuem responsabilidades separadas e coerentes com a arquitetura. |
| AC-06 | Inicialização | A aplicação pode ser iniciada localmente conforme o README. |

## 4. Ingestão e indexação

| ID | Critério | Condição de aprovação |
|---|---|---|
| AC-07 | Extração de PDF | O sistema extrai texto de PDFs válidos. |
| AC-08 | Metadados | Os documentos preservam identificação, origem e informações de página disponíveis. |
| AC-09 | Chunking | Os documentos são segmentados conforme os parâmetros configurados. |
| AC-10 | Rastreabilidade | Cada segmento pode ser associado ao documento e à página de origem. |
| AC-11 | Embeddings | O sistema gera embeddings por meio do provedor configurado. |
| AC-12 | Indexação vetorial | Os segmentos são armazenados e recuperados no ChromaDB. |
| AC-13 | Indexação lexical | O sistema constrói e utiliza o índice BM25. |
| AC-14 | Reindexação | O sistema trata reprocessamento sem criar duplicações indevidas. |

## 5. Recuperação e geração

| ID | Critério | Condição de aprovação |
|---|---|---|
| AC-15 | Recuperação vetorial | Uma consulta retorna segmentos semanticamente relacionados. |
| AC-16 | Recuperação BM25 | Uma consulta retorna segmentos lexicalmente relevantes. |
| AC-17 | Recuperação híbrida | Os resultados são combinados por RRF. |
| AC-18 | Contexto | O sistema monta o contexto respeitando o limite configurado. |
| AC-19 | Geração | O modelo produz respostas utilizando o contexto recuperado. |
| AC-20 | Referências | As fontes apresentadas correspondem aos segmentos efetivamente utilizados. |
| AC-21 | Ausência de contexto | O sistema reconhece quando não há evidências suficientes para responder. |
| AC-22 | Rastreabilidade | É possível inspecionar os resultados de recuperação e as fontes utilizadas. |
| AC-23 | Tratamento de falhas | Falhas de API e respostas inválidas são tratadas sem encerrar indevidamente a aplicação. |

## 6. Interface conversacional

| ID | Critério | Condição de aprovação |
|---|---|---|
| AC-24 | Envio de mensagens | O usuário consegue enviar perguntas pela interface. |
| AC-25 | Exibição de respostas | As respostas são apresentadas corretamente. |
| AC-26 | Histórico | O contexto conversacional é mantido durante a sessão. |
| AC-27 | Referências visíveis | As referências documentais são apresentadas de forma compreensível. |
| AC-28 | Nova conversa | O usuário consegue iniciar uma nova conversa. |
| AC-29 | Erros de interface | Mensagens de erro são compreensíveis e não expõem dados sensíveis. |

## 7. Planejamento de projetos

| ID | Critério | Condição de aprovação |
|---|---|---|
| AC-30 | Início do planejamento | O usuário consegue iniciar um novo planejamento. |
| AC-31 | Levantamento progressivo | O chatbot solicita informações de forma contextualizada e gradual. |
| AC-32 | Contexto do planejamento | As respostas anteriores são consideradas nas próximas interações. |
| AC-33 | Identificação de lacunas | O sistema identifica informações relevantes ainda não fornecidas. |
| AC-34 | Identificação de inconsistências | O sistema aponta contradições relevantes entre decisões. |
| AC-35 | Organização dos dados | As informações são armazenadas em estrutura própria, independente da interface. |
| AC-36 | Arquitetura e tecnologias | O sistema auxilia na definição técnica e apresenta justificativas. |
| AC-37 | Escopo e etapas | O planejamento organiza escopo, restrições e etapas de implementação. |
| AC-38 | Consolidação | O usuário consegue revisar e consolidar as decisões do planejamento. |

## 8. Geração e exportação do Harness

| ID | Critério | Condição de aprovação |
|---|---|---|
| AC-39 | Geração de documentos | O sistema produz documentos técnicos a partir do planejamento consolidado. |
| AC-40 | Geração de Harness | O sistema gera um conjunto coerente de artefatos para agentes externos. |
| AC-41 | Coerência | Os documentos não apresentam decisões incompatíveis com o planejamento aprovado. |
| AC-42 | Ausência de invenções | Informações não fornecidas ou não decididas são identificadas, não inventadas. |
| AC-43 | Revisão individual | O usuário consegue revisar cada documento separadamente. |
| AC-44 | Atualização | O usuário consegue atualizar documentos sem perder indevidamente os demais. |
| AC-45 | Exportação | O conjunto aprovado pode ser exportado em estrutura organizada. |
| AC-46 | Integridade | Os arquivos exportados possuem nomes, formatos e conteúdo válidos. |

## 9. Avaliação do RAG

Os critérios detalhados deste módulo estão definidos em `docs/specs/spec_evaluation.md`.

| ID | Critério | Condição de aprovação |
|---|---|---|
| AC-47 | Dataset | O arquivo `data/evaluation/evaluation_dataset.json` contém pelo menos 20 casos principais válidos; 25 é o alvo recomendado, cobrindo cinco categorias e buscando equilíbrio sem cotas artificiais. |
| AC-48 | Referências | Perguntas, referências, contextos e evidências possuem correspondência revisada por uma pessoa; a validação automatizada não declara qualidade semântica. |
| AC-49 | Casos negativos | O conjunto complementar possui pelo menos cinco casos sem resposta disponível, separados dos casos principais. |
| AC-50 | BM25-only | O experimento de recuperação lexical pode ser executado. |
| AC-51 | Vetorial-only | O experimento de recuperação vetorial pode ser executado. |
| AC-52 | Híbrido | O experimento BM25 + vetorial + RRF pode ser executado. |
| AC-53 | Comparabilidade | Os experimentos utilizam as mesmas condições definidas na especificação de avaliação. |
| AC-54 | Métricas | Faithfulness, Response Relevancy, Context Precision e Context Recall são calculadas quando aplicáveis. |
| AC-55 | Evidências | As execuções registram documentos, páginas, segmentos e rankings recuperados. |
| AC-56 | Tempos | Os tempos de recuperação, geração e avaliação são registrados. |
| AC-57 | Relatório HTML | O sistema gera relatório consolidado em HTML. |
| AC-58 | Resultados estruturados | Os resultados são exportados em JSON e CSV. |
| AC-59 | Reprodutibilidade | As configurações, versões e modelos utilizados são registrados. |
| AC-60 | Falhas | Execuções incompletas e erros são identificados e diferenciados de resultados válidos. |

## 10. Testes e qualidade

| ID | Critério | Condição de aprovação |
|---|---|---|
| AC-61 | Testes unitários | Os principais componentes possuem testes unitários. |
| AC-62 | Testes de integração | Os principais fluxos entre módulos são testados. |
| AC-63 | Testes funcionais | Os fluxos de consulta, planejamento, Harness e avaliação são validados. |
| AC-64 | Regressão | Alterações relevantes não quebram funcionalidades anteriormente aprovadas. |
| AC-65 | Tratamento de erros | Falhas previsíveis são tratadas e registradas adequadamente. |

## 11. Documentação e entrega

| ID | Critério | Condição de aprovação |
|---|---|---|
| AC-66 | README | Contém instruções de instalação, configuração e execução. |
| AC-67 | Dependências | As dependências necessárias estão documentadas. |
| AC-68 | `.env.example` | Apresenta as variáveis necessárias sem credenciais reais. |
| AC-69 | `.gitignore` | Impede versionamento de arquivos sensíveis e artefatos locais. |
| AC-70 | Manifest | `manifest.yaml` descreve os componentes e artefatos da entrega. |
| AC-71 | Especificações | Os documentos técnicos correspondem à implementação validada ou registram desvios aprovados. |
| AC-72 | Repositório | O código-fonte e os documentos necessários estão organizados e versionados. |

## 12. Condição geral de conclusão

A primeira versão do DevIABot será considerada concluída quando:

1. Os critérios obrigatórios estiverem aprovados.
2. Não existirem falhas críticas conhecidas sem registro.
3. Os fluxos centrais estiverem funcionais.
4. Os testes pertinentes tiverem sido executados.
5. A documentação de instalação e utilização estiver atualizada.
6. Os resultados da avaliação estiverem disponíveis, incluindo limitações identificadas.

A aprovação dos critérios deverá ser sustentada por evidências, como resultados de testes, capturas de tela, arquivos gerados, relatórios e registros de execução.

## 13. Registro de validação

O agente deverá manter um registro atualizado dos critérios:

| ID | Estado | Evidência / observação |
|---|---|---|
| AC-01 a AC-72 | Pendente | Atualizar conforme a implementação |

A tabela deverá ser preenchida progressivamente durante o desenvolvimento.
