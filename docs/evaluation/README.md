# Avaliação do RAG — DevIABot

Este diretório contém os arquivos auxiliares relacionados à avaliação experimental do mecanismo Retrieval-Augmented Generation (RAG) do DevIABot.

A metodologia, as métricas e os critérios de avaliação estão definidos em:

`docs/specs/spec_evaluation.md`

Este README complementa a especificação, apresentando a organização dos dados e os procedimentos esperados para execução e análise dos experimentos.

## 1. Objetivos

A avaliação deverá permitir:

- Analisar a qualidade das informações recuperadas.
- Avaliar a fundamentação das respostas.
- Comparar recuperação lexical, vetorial e híbrida.
- Identificar limitações do pipeline.
- Registrar evidências e tempos de execução.
- Produzir relatórios reproduzíveis.

## 2. Organização dos arquivos

```text
docs/
└── evaluation/
    ├── README.md
    └── evaluation_dataset.schema.json

data/
└── evaluation/
    └── evaluation_dataset.json

reports/
└── <identificador-da-execucao>/
    ├── report.html
    ├── results.json
    ├── results.csv
    └── metadata.json
```

A estrutura de `reports/` representa a organização esperada para os resultados. Poderá ser ajustada durante a implementação, desde que os formatos e os requisitos de rastreabilidade sejam preservados.

## 3. Dataset

O conjunto de avaliação será armazenado em:

`data/evaluation/evaluation_dataset.json`

Ele deverá ser independente da base documental utilizada pelo RAG.

O dataset será organizado em duas partes:

### 3.1. Casos principais

Deverá possuir pelo menos 20 casos válidos, com meta inicial recomendada de 25.

Os casos deverão conter:

- Identificador único.
- Categoria.
- Pergunta.
- Resposta de referência.
- Contextos de referência.
- Documentos de origem.
- Páginas de origem.
- Fatos esperados.

A meta de 25 casos contempla cinco categorias, com cinco casos em cada uma:

1. Conceitos fundamentais.
2. Desenvolvimento assistido por IA.
3. Harness e agentes.
4. Arquitetura e RAG.
5. Perguntas integradas.

A distribuição poderá ser ajustada caso a composição do corpus documental justifique outra organização, desde que as categorias e a cobertura sejam documentadas.

### 3.2. Casos negativos

Além dos casos principais, deverão existir cinco casos negativos complementares.

Esses casos deverão conter perguntas sem resposta disponível na base documental.

O objetivo é avaliar se o DevIABot reconhece a ausência de evidências suficientes e evita inventar informações.

Os casos negativos serão avaliados separadamente das quatro métricas principais do RAGAS.

## 4. Estrutura e validação

O arquivo `evaluation_dataset.schema.json` define o contrato estrutural esperado para o dataset.

Antes da execução dos experimentos, validar:

- Estrutura geral do JSON.
- Presença dos campos obrigatórios.
- Identificadores únicos.
- Categorias válidas.
- Referências dos casos principais.
- Organização dos casos negativos.
- Quantidade mínima de casos válidos.

A validação estrutural não substitui a revisão humana da qualidade das perguntas, respostas de referência e contextos.

## 5. Estratégias experimentais

Serão executadas três estratégias:

| Experimento | Estratégia |
|---|---|
| A | Recuperação lexical BM25 |
| B | Recuperação vetorial ChromaDB |
| C | Recuperação híbrida BM25 + ChromaDB + RRF |

Cada caso principal deverá ser executado nas três estratégias.

As condições de comparação deverão permanecer equivalentes conforme `spec_evaluation.md`.

## 6. Métricas

Utilizar RAGAS para calcular:

- Faithfulness.
- Response Relevancy.
- Context Precision.
- Context Recall.

As métricas deverão ser calculadas individualmente e agregadas por estratégia.

O modelo avaliador deverá ser configurável e registrado em cada execução.

A configuração inicial prevista é `google/gemini-3.1-flash-lite`, acessada pelo OpenRouter.

A disponibilidade, a compatibilidade e o comportamento do avaliador deverão ser verificados durante a implementação.

## 7. Execução

A implementação deverá disponibilizar um procedimento documentado para executar a avaliação completa ou, quando tecnicamente viável, subconjuntos controlados.

O procedimento deverá:

1. Validar o ambiente.
2. Validar o dataset.
3. Verificar o corpus e os índices.
4. Verificar a disponibilidade dos modelos.
5. Executar as três estratégias.
6. Gerar as respostas.
7. Calcular as métricas.
8. Registrar evidências e tempos.
9. Avaliar os casos negativos.
10. Gerar os arquivos de saída.

O comando definitivo deverá ser documentado após a implementação do ponto de entrada do módulo de avaliação. Não presumir comandos que ainda não tenham sido implementados.

## 8. Resultados

Cada execução deverá possuir um identificador único.

Os resultados deverão incluir:

- Relatório HTML.
- Dados individuais em JSON.
- Dados tabulares em CSV.
- Metadados da execução.

Os dados deverão permitir reconstruir as tabelas e os gráficos sem executar novamente as chamadas aos modelos.

As falhas deverão ser identificadas separadamente das pontuações válidas.

## 9. Reprodutibilidade

Registrar:

- Data e horário.
- Versão do projeto.
- Versão do dataset.
- Identificação do corpus.
- Modelos utilizados.
- Versão do RAGAS.
- Parâmetros de recuperação.
- Parâmetros de geração.
- Configurações de avaliação.

As execuções deverão utilizar os mesmos parâmetros para permitir comparação.

## 10. Cuidados metodológicos

- Não utilizar respostas geradas pelo próprio sistema como única fonte das referências.
- Não indexar o dataset como parte do corpus.
- Não misturar casos negativos às métricas principais sem justificativa.
- Não tratar falhas de API como pontuação zero.
- Não alterar parâmetros entre estratégias sem registrar a alteração.
- Não interpretar resultados exploratórios como garantia universal de qualidade.
- Não ocultar resultados desfavoráveis.
- Submeter amostras relevantes à inspeção humana.

## 11. Referências

- `docs/specs/spec_evaluation.md`
- `docs/specs/rag_spec.md`
- `skills/evaluation-reports/SKILL.md`
- `ACCEPTANCE_CRITERIA.md`

A especificação de avaliação prevalece em caso de divergência entre este README e os requisitos metodológicos do projeto.