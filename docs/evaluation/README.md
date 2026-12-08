# Avaliação do RAG — DevIABot

Este diretório contém os arquivos auxiliares relacionados à avaliação experimental do mecanismo Retrieval-Augmented Generation (RAG) do DevIABot.

A metodologia, as métricas e os critérios de avaliação estão definidos em:

`docs/specs/spec_evaluation.md`

Este README complementa a especificação, apresentando a organização dos dados e o procedimento implementado para executar e analisar os experimentos.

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

Deverá possuir pelo menos 20 casos principais válidos, com alvo inicial recomendado de 25.

Os casos deverão conter:

- Identificador único.
- Categoria.
- Pergunta.
- Resposta de referência.
- Contextos de referência.
- Documentos de origem.
- Páginas de origem.
- Fatos esperados.

Os casos deverão cobrir cinco categorias temáticas:

1. Conceitos fundamentais.
2. Desenvolvimento assistido por IA.
3. Harness e agentes.
4. Arquitetura e RAG.
5. Perguntas integradas.

Deve-se buscar uma distribuição equilibrada entre as categorias conforme a cobertura real do corpus, sem exigir o preenchimento artificial de cotas.

### 3.2. Casos negativos

Além dos casos principais, deverão existir pelo menos cinco casos negativos complementares.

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

A validação automatizada é estrutural e documental: verifica o schema, os PDFs citados e se cada página informada existe em pelo menos um dos PDFs do caso. O schema mantém documentos e páginas em listas separadas, por isso a ferramenta não associa cada página a um documento específico. Ela também não comprova correspondência semântica entre pergunta, referência, contextos e evidências. Essas verificações são responsabilidade da revisão humana.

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

Com o ambiente virtual ativado, execute na raiz do repositório:

```powershell
$env:PYTHONPATH = "src"
python -m deviabot.evaluation
```

Em Linux/macOS:

```bash
PYTHONPATH=src python -m deviabot.evaluation
```

O caminho do dataset e de relatórios pode ser substituído por `--dataset` e `--reports-dir`. O comando valida o schema, a quantidade mínima, os documentos/páginas de origem, a correspondência dos índices BM25/Chroma e o modelo de embeddings antes de iniciar as chamadas aos modelos. Uma falha de pré-requisito interrompe a execução sem criar uma pontuação.

A avaliação executa chamadas ao modelo gerador, ao provedor de embeddings para Vector/Hybrid e ao avaliador RAGAS. Use-a sob demanda; chamadas ao provedor podem ter custo. Cada execução recebe diretório próprio em `reports/<run_id>/` com `report.html`, `results.json`, `results.csv` e `metadata.json`.

O arquivo do dataset ainda precisa ser criado e revisado por pessoas. Use `evaluation_dataset.schema.json` como contrato; não preencha casos com perguntas, referências ou evidências sintéticas. Sem o dataset curado, a avaliação termina com mensagem de dataset ausente.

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
