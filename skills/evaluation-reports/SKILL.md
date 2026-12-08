---
name: evaluation-reports
description: Orienta a implementação dos experimentos controlados de avaliação do RAG, integração com RAGAS, métricas, dataset, rastreabilidade, tratamento de falhas e geração de relatórios HTML, JSON e CSV. Consultar ao implementar ou modificar o módulo de avaliação.
---

# Skill: Evaluation & Reports

## 1. Objetivo

Implementar um módulo de avaliação que permita analisar a qualidade da recuperação e das respostas produzidas pelo RAG do DevIABot.

A avaliação deverá permitir comparar estratégias de recuperação em condições controladas, registrar evidências e gerar relatórios reproduzíveis.

## 2. Fontes de referência

Consultar obrigatoriamente:

- `docs/specs/spec_evaluation.md`
- `docs/specs/rag_spec.md`
- `docs/specs/project_spec.md`
- `ACCEPTANCE_CRITERIA.md`
- `config/settings.yaml`
- `docs/evaluation/README.md`
- `docs/evaluation/evaluation_dataset.schema.json`

A especificação de avaliação é a fonte principal desta Skill.

## 3. Escopo

O módulo deverá contemplar:

- Dataset de avaliação.
- Execução de experimentos.
- Comparação de estratégias de recuperação.
- Geração de respostas.
- Cálculo das métricas RAGAS.
- Registro de evidências.
- Registro de tempos e falhas.
- Análise de resultados.
- Relatórios HTML.
- Dados brutos em JSON e CSV.

Não implementar treinamento ou fine-tuning de modelos.

Não transformar a avaliação em um benchmark genérico de provedores de LLM.

## 4. Dataset de avaliação

### 4.1. Localização

O dataset deverá permanecer em:

`data/evaluation/evaluation_dataset.json`

Esse arquivo deverá ser independente da base documental do RAG.

Nunca indexar o dataset como parte do corpus de conhecimento.

### 4.2. Quantidade

O conjunto principal deverá conter pelo menos 20 casos válidos, com alvo inicial recomendado de 25. Além dele, manter pelo menos cinco casos negativos complementares, contabilizados separadamente.

A quantidade de casos negativos não será contabilizada no mínimo de casos principais.

### 4.3. Categorias

Organizar os casos principais nas cinco categorias temáticas:

1. Conceitos fundamentais.
2. Desenvolvimento assistido por IA.
3. Harness e agentes.
4. Arquitetura e RAG.
5. Perguntas integradas.

Buscar uma distribuição equilibrada entre as categorias conforme o corpus, sem exigir cotas artificiais por categoria.

### 4.4. Referências

Cada caso principal deverá possuir:

- Identificador único.
- Categoria.
- Pergunta.
- Resposta de referência.
- Contextos de referência.
- Documentos de origem.
- Páginas de origem.
- Fatos esperados.

As respostas e os contextos de referência deverão ser revisados por uma pessoa. A validação automatizada cobre estrutura e existência dos documentos e páginas; a correspondência semântica entre perguntas, referências, contextos e evidências exige revisão humana. Como o schema mantém documentos e páginas em listas separadas, a ferramenta não associa automaticamente cada página a um documento específico.

Não utilizar exclusivamente respostas produzidas pelo próprio sistema avaliado para construir as referências.

### 4.5. Casos negativos

Manter cinco casos complementares sem resposta disponível na base documental.

Esses casos deverão avaliar:

- Reconhecimento de ausência de evidências.
- Capacidade de abstenção.
- Ausência de afirmações inventadas.
- Ausência de citações inexistentes.

Os casos negativos deverão ser avaliados separadamente das quatro métricas principais, conforme a especificação.

## 5. Estratégias experimentais

Implementar três estratégias:

### Experimento A — BM25

Recuperação lexical utilizando correspondência textual.

### Experimento B — ChromaDB

Recuperação vetorial utilizando embeddings e similaridade semântica.

### Experimento C — BM25 + ChromaDB + RRF

Recuperação híbrida com fusão dos rankings por Reciprocal Rank Fusion.

As estratégias deverão compartilhar a mesma infraestrutura de geração e avaliação sempre que possível.

## 6. Controle experimental

Para permitir comparação válida, manter constantes:

- Corpus documental.
- Versão da base indexada.
- Dataset.
- Estratégia de chunking.
- Modelo gerador.
- Prompt de geração.
- Temperatura.
- Limite de tokens de saída.
- Orçamento de contexto.
- Modelo avaliador.
- Configuração das métricas.

A principal variável independente deverá ser a estratégia de recuperação.

Não alterar parâmetros silenciosamente entre experimentos.

Se uma alteração for necessária, registrar a configuração e identificar a execução como um experimento diferente.

## 7. Métricas RAGAS

Utilizar as quatro métricas definidas na especificação:

### 7.1. Faithfulness

Avalia se as afirmações produzidas na resposta são sustentadas pelos contextos recuperados.

Uma pontuação baixa pode indicar afirmações sem suporte documental.

### 7.2. Response Relevancy

Avalia a relevância da resposta em relação à pergunta do usuário.

Uma pontuação baixa pode indicar respostas inadequadas ou pouco relacionadas à solicitação.

### 7.3. Context Precision

Avalia a priorização de informações relevantes entre os contextos recuperados.

Uma pontuação baixa pode indicar presença de trechos irrelevantes em posições prioritárias.

### 7.4. Context Recall

Avalia se os contextos recuperados contemplam as informações necessárias para responder à pergunta de referência.

Uma pontuação baixa pode indicar ausência de evidências importantes na recuperação.

### 7.5. Implementação

- Utilizar RAGAS como framework principal.
- Fixar e registrar a versão utilizada.
- Verificar compatibilidade das métricas com os campos do dataset.
- Registrar falhas de avaliação.
- Preservar os resultados individuais.
- Calcular agregações por estratégia.

Não presumir que os identificadores internos das métricas sejam iguais aos seus nomes de apresentação. Utilizar os identificadores compatíveis com a versão efetivamente instalada do RAGAS.

## 8. Modelo avaliador

O modelo avaliador deverá ser configurável e, preferencialmente, diferente do gerador.

A configuração inicial aprovada para os experimentos é:

`google/gemini-3.1-flash-lite`

O modelo deverá ser acessado pelo provedor configurado, inicialmente OpenRouter.

A implementação deverá permitir substituição por outro modelo compatível.

Registrar em cada execução:

- Provedor.
- Identificador do modelo.
- Configurações relevantes.
- Versão do RAGAS.
- Estado das avaliações.

Não utilizar automaticamente o modelo gerador como avaliador.

Não executar avaliações sem verificar a disponibilidade das credenciais e do modelo.

## 9. Protocolo experimental

### 9.1. Preparação

Antes de executar:

1. Verificar integridade do corpus.
2. Confirmar a versão dos índices.
3. Validar o dataset.
4. Confirmar a disponibilidade dos modelos.
5. Validar as configurações.
6. Verificar o ambiente.
7. Confirmar que os experimentos utilizarão as mesmas condições.

### 9.2. Execução

Para cada caso principal e cada estratégia:

1. Recuperar os segmentos.
2. Registrar rankings e evidências.
3. Aplicar o limite de contexto.
4. Gerar a resposta.
5. Registrar a resposta.
6. Calcular as métricas.
7. Registrar os tempos.
8. Armazenar o resultado individual.

Executar os mesmos casos nas três estratégias.

### 9.3. Casos negativos

Executar todos os casos negativos (mínimo de cinco) utilizando a recuperação híbrida como estratégia principal.

Registrar:

- Pergunta.
- Contextos recuperados.
- Resposta.
- Evidências disponíveis.
- Reconhecimento de insuficiência de informações.
- Presença de afirmações sem suporte.
- Avaliação humana.

### 9.4. Repetibilidade

Registrar todas as configurações necessárias para identificar as condições de uma execução.

Não presumir determinismo absoluto em serviços externos.

Reexecuções deverão possuir identificadores próprios e não sobrescrever resultados anteriores sem justificativa.

## 10. Rastreabilidade

Cada execução deverá possuir identificador único.

Registrar, quando aplicável:

- Data e horário.
- Versão do DevIABot.
- Versão do dataset.
- Identificação do corpus.
- Modelo gerador.
- Modelo avaliador.
- Versão do RAGAS.
- Parâmetros de recuperação.
- Parâmetros de geração.
- Estratégia experimental.
- Identificadores dos chunks.
- Documentos e páginas de origem.
- Rankings BM25 e vetorial.
- Resultado RRF.
- Contextos enviados à LLM.
- Resposta gerada.
- Métricas.
- Tempos de execução.
- Estado final.

Não armazenar chaves de API nos resultados.

## 11. Tratamento de falhas

Diferenciar claramente:

- Avaliação concluída.
- Avaliação parcialmente concluída.
- Falha de recuperação.
- Falha de geração.
- Falha do avaliador.
- Falha de comunicação com API.
- Timeout.
- Limite de requisições.

Uma falha técnica não poderá ser registrada como pontuação zero de uma métrica.

Resultados incompletos deverão ser identificados e excluídos das comparações que exigirem execuções completas.

## 12. Dados de saída

Gerar:

- Relatório consolidado em HTML.
- Resultados individuais em JSON.
- Resultados tabulares em CSV.
- Metadados de execução em JSON ou YAML.

Os dados brutos deverão permitir reconstruir tabelas e gráficos sem executar novamente as chamadas aos modelos.

O relatório deverá ser produzido automaticamente ao final da execução, inclusive quando houver falhas parciais devidamente identificadas.

## 13. Estrutura do relatório HTML

O relatório deverá contemplar:

1. Resumo executivo.
2. Configuração experimental.
3. Resultados gerais.
4. Análise individual por pergunta.
5. Análise da recuperação.
6. Desempenho operacional.
7. Casos negativos.
8. Diagnóstico.
9. Conclusão e limitações.

### 13.1. Resultados gerais

Apresentar:

- Médias das quatro métricas.
- Medianas.
- Desvios padrão, quando aplicáveis.
- Quantidade de execuções concluídas.
- Quantidade de falhas.
- Tempos médios.
- Comparação entre estratégias.

### 13.2. Resultados individuais

Apresentar:

- Pergunta.
- Categoria.
- Resposta gerada.
- Estratégia.
- Pontuações.
- Contextos recuperados.
- Fontes.
- Estado da execução.

### 13.3. Diagnóstico

As interpretações automáticas deverão ser apresentadas como hipóteses diagnósticas.

Não afirmar que uma pontuação baixa comprova isoladamente uma causa específica.

A análise deverá considerar o contexto da pergunta, os trechos recuperados e a resposta gerada.

## 14. Custos e limites

O módulo deverá:

- Registrar quantidade de requisições.
- Registrar consumo de tokens, quando disponibilizado.
- Tratar limites e indisponibilidade.
- Evitar reexecutar avaliações concluídas sem necessidade.
- Permitir reutilização dos resultados armazenados.
- Informar quando uma avaliação estiver incompleta.
- Permitir execução controlada.

As chamadas ao avaliador deverão ser executadas sob demanda, não a cada interação comum do chatbot.

## 15. Organização dos resultados

Utilizar `reports/` como diretório de saída dos relatórios.

Organizar os resultados por identificador de execução, evitando sobrescritas acidentais.

Uma execução deverá possuir arquivos suficientes para identificar:

- Dados individuais.
- Dados tabulares.
- Metadados.
- Relatório HTML.

A estrutura final poderá ser ajustada durante a implementação, desde que os formatos e requisitos da especificação sejam preservados.

## 16. Testes obrigatórios

Implementar testes para:

- Validação do dataset.
- Carregamento de casos.
- Separação de casos principais e negativos.
- Execução simulada das três estratégias.
- Mapeamento de campos para RAGAS.
- Cálculo das métricas.
- Agregação de resultados.
- Registro de evidências.
- Registro de tempos.
- Tratamento de falhas.
- Geração de JSON.
- Geração de CSV.
- Geração de HTML.
- Preservação dos metadados.
- Reutilização de resultados.

## 17. Critérios de conclusão

A implementação deverá atender aos critérios EVA-01 a EVA-16 definidos em `docs/specs/spec_evaluation.md`.

Em especial:

- Dataset principal com pelo menos 20 casos válidos.
- Cinco casos negativos complementares.
- Três estratégias experimentais.
- Quatro métricas calculadas.
- Condições equivalentes.
- Rastreabilidade.
- Relatório HTML.
- Dados JSON e CSV.
- Reprodutibilidade.
- Tratamento adequado de falhas.

As metas quantitativas de qualidade deverão ser definidas após a obtenção de uma baseline, conforme a especificação.

## 18. Restrições

Não:

- Misturar casos negativos às métricas principais sem justificativa metodológica.
- Utilizar respostas do próprio sistema como única fonte das referências.
- Alterar variáveis entre estratégias.
- Tratar falhas como pontuações válidas.
- Ocultar resultados desfavoráveis.
- Apresentar hipóteses diagnósticas como certezas.
- Reexecutar chamadas pagas desnecessariamente.
- Armazenar credenciais nos relatórios.
