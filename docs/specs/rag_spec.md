# rag_spec.md

**Projeto:** DevIABot  
**Documento relacionado:** `docs/specs/project_spec.md`  
**Documento complementar:** `docs/specs/spec_evaluation.md`  
---

# 1. Objetivo

Esta especificação define a arquitetura técnica, os componentes, os processos e os critérios de implementação do sistema Retrieval-Augmented Generation (RAG) do DevIABot.

O objetivo é estabelecer um pipeline capaz de recuperar informações relevantes em uma base documental previamente selecionada e utilizá-las como contexto para a geração de respostas por modelos de linguagem.

O sistema deverá combinar recuperação lexical e semântica, utilizando Reciprocal Rank Fusion (RRF) para produzir resultados híbridos.

Além da funcionalidade de consulta técnica, a arquitetura deverá permitir a avaliação sistemática do RAG, possibilitando comparar diferentes estratégias de recuperação e analisar a qualidade das respostas produzidas.

Esta especificação complementa a `project_spec.md` e deverá ser utilizada como referência técnica durante a implementação.

# 2. Escopo

## 2.1. Funcionalidades contempladas

O módulo RAG deverá contemplar:

- Ingestão controlada de documentos PDF.
- Extração e normalização de conteúdo.
- Segmentação dos documentos em chunks.
- Geração de embeddings.
- Armazenamento vetorial utilizando ChromaDB.
- Indexação lexical utilizando BM25.
- Recuperação vetorial.
- Recuperação lexical.
- Recuperação híbrida utilizando RRF.
- Montagem de contexto para geração.
- Integração com modelos de linguagem.
- Apresentação de referências documentais.
- Registro de informações para rastreabilidade.
- Suporte ao módulo de avaliação definido em `spec_evaluation.md`.

## 2.2. Limites

Não fazem parte do escopo inicial:

- Pesquisa automática na internet.
- Ingestão automática de arquivos enviados durante conversas.
- Atualização automática da base documental por fontes externas.
- Treinamento ou fine-tuning de modelos.
- Re-ranking com modelos especializados.
- Implementação de OCR para documentos digitalizados.
- Recuperação multimodal de imagens, tabelas ou gráficos.
- Utilização de múltiplos agentes autônomos no pipeline RAG.

A arquitetura poderá permitir a incorporação dessas funcionalidades futuramente, mas elas não deverão ser requisitos da primeira versão.

# 3. Visão geral da arquitetura

## 3.1. Pipeline de ingestão

O processo de ingestão deverá transformar documentos originais em unidades de informação que possam ser recuperadas posteriormente.

```text
             DOCUMENTOS PDF
                    |
                    v
              EXTRAÇÃO TEXTUAL
                    |
                    v
             NORMALIZAÇÃO
                    |
                    v
              CHUNKING
                    |
                    v
          GERAÇÃO DE METADADOS
                    |
                    v
           GERAÇÃO DE EMBEDDINGS
                    |
             +------+------+
             |             |
             v             v
       CHROMADB          BM25
      ÍNDICE VETORIAL  ÍNDICE LEXICAL
             |             |
             +------+------+
                    |
                    v
             BASE INDEXADA
```

## 3.2. Pipeline de consulta

```text
                PERGUNTA DO USUÁRIO
                         |
                         v
                 ORQUESTRAÇÃO
                         |
                         v
                PREPARAÇÃO DA QUERY
                         |
              +----------+----------+
              |                     |
              v                     v
       BUSCA VETORIAL          BUSCA LEXICAL
         CHROMADB                 BM25
              |                     |
              v                     v
       RANKING VETORIAL       RANKING BM25
              |                     |
              +----------+----------+
                         |
                         v
                   FUSÃO RRF
                         |
                         v
               SELEÇÃO DE CHUNKS
                         |
                         v
                MONTAGEM DO CONTEXTO
                         |
                         v
                  MODELO DE LINGUAGEM
                         |
                         v
                  RESPOSTA GERADA
                         |
                         v
                REFERÊNCIAS E FONTES
```

O pipeline deverá possuir componentes independentes para que as estratégias de recuperação possam ser executadas isoladamente ou combinadas.

# 4. Ingestão documental

## 4.1. Origem dos documentos

A base documental será composta por arquivos previamente selecionados e disponibilizados pelos responsáveis pelo projeto.

Os documentos deverão ser armazenados em:

`data/documents/`

A primeira versão trabalhará com arquivos PDF.

A ingestão será iniciada por um processo controlado, preferencialmente por um script ou comando próprio, separado da interface conversacional.

A aplicação não deverá executar novamente toda a ingestão a cada inicialização.

## 4.2. Extração textual

A extração deverá utilizar PyMuPDF.

O processamento deverá:

1. Identificar os arquivos disponíveis.
2. Abrir cada PDF.
3. Extrair o texto página por página.
4. Preservar a numeração das páginas.
5. Normalizar o conteúdo extraído.
6. Identificar documentos sem conteúdo textual utilizável.
7. Registrar erros de processamento.

A extração deverá preservar a relação entre o conteúdo e sua página de origem.

Documentos digitalizados sem camada textual deverão ser identificados como não processáveis pelo pipeline inicial. A aplicação não deverá tratá-los silenciosamente como documentos vazios.

## 4.3. Normalização

A normalização deverá remover ruídos que prejudiquem a recuperação, sem descaracterizar o conteúdo original.

Poderão ser aplicadas operações como:

- Remoção de espaços excessivos.
- Normalização de quebras de linha.
- Remoção de caracteres de controle.
- Correção de espaçamento decorrente da extração.
- Identificação de páginas vazias.

O texto original extraído deverá ser preservado sempre que necessário para auditoria e rastreabilidade.

A normalização não deverá remover indiscriminadamente acentos, pontuação, termos técnicos ou caracteres relevantes.

A representação utilizada para recuperação lexical poderá possuir uma versão normalizada específica, independente do texto original utilizado na geração.

## 4.4. Metadados dos documentos

Cada documento deverá possuir metadados que permitam identificá-lo e rastrear sua origem.

Campos mínimos:

| Campo | Descrição |
|---|---|
| `document_id` | Identificador único do documento |
| `filename` | Nome do arquivo original |
| `source_path` | Caminho relativo do arquivo |
| `file_hash` | Hash do conteúdo do arquivo |
| `page_count` | Quantidade de páginas |
| `ingested_at` | Data e horário da ingestão |
| `document_type` | Tipo do documento |
| `title` | Título, quando identificável |

O `file_hash` deverá permitir identificar alterações no conteúdo dos documentos e evitar reprocessamentos desnecessários.

# 5. Segmentação dos documentos (Chunking)

## 5.1. Objetivo

O chunking consiste em dividir os documentos em segmentos menores para facilitar a recuperação de informações específicas.

A segmentação deverá equilibrar:

- Preservação do contexto.
- Precisão da recuperação.
- Limites de tokens dos modelos.
- Quantidade de informação enviada à LLM.
- Rastreabilidade até o documento original.

Chunks muito pequenos podem perder contexto. Chunks muito grandes podem incluir informações irrelevantes e reduzir a precisão da recuperação.

## 5.2. Estratégia

Será utilizada inicialmente uma estratégia de segmentação baseada em tamanho de tokens, respeitando sempre que possível os limites naturais do documento.

A segmentação deverá:

1. Preservar a ordem original do conteúdo.
2. Evitar dividir frases ou parágrafos sem necessidade.
3. Respeitar limites de páginas e seções quando possível.
4. Utilizar sobreposição entre segmentos consecutivos.
5. Registrar a página ou o intervalo de páginas de origem.

Quando um segmento ultrapassar o tamanho configurado, deverá ser dividido em unidades menores.

A implementação deverá evitar a criação de chunks compostos apenas por espaços, cabeçalhos repetidos ou conteúdo sem valor informacional.

## 5.3. Parâmetros iniciais

Os seguintes valores serão utilizados como ponto de partida experimental:

| Parâmetro | Valor inicial |
|---|---:|
| Tamanho máximo do chunk | 700 tokens |
| Sobreposição | 100 tokens |
| Tamanho mínimo | 50 tokens |

Esses valores não representam limites definitivos. Deverão permanecer configuráveis e poderão ser ajustados após testes com os documentos reais.

O mesmo processo de chunking deverá ser utilizado nas três estratégias de recuperação durante os experimentos de avaliação.

Isso é necessário para que a comparação entre BM25, recuperação vetorial e recuperação híbrida altere apenas a estratégia de recuperação.

## 5.4. Tokenização

A contagem de tokens deverá considerar o modelo utilizado na etapa correspondente.

A biblioteca `tiktoken` poderá ser utilizada quando houver compatibilidade adequada com o modelo selecionado.

Caso o tokenizer do modelo de embeddings seja diferente, a implementação deverá considerar essa diferença e evitar assumir equivalência entre contagens de tokens.

O componente de chunking deverá possuir uma abstração que permita substituir o tokenizer sem alterar o restante do pipeline.

## 5.5. Metadados dos chunks

Cada chunk deverá possuir:

| Campo | Descrição |
|---|---|
| `chunk_id` | Identificador único e estável do chunk |
| `document_id` | Documento de origem |
| `content` | Texto do segmento |
| `page_start` | Primeira página de origem |
| `page_end` | Última página de origem |
| `chunk_index` | Posição do chunk no documento |
| `token_count` | Quantidade aproximada de tokens |
| `section_title` | Seção de origem, quando identificável |
| `file_hash` | Hash do documento original |

O identificador deverá ser estável para permitir rastreamento e comparação entre execuções.

A estrutura de metadados deverá ser compatível com os requisitos de armazenamento do ChromaDB e do índice BM25.

# 6. Geração de embeddings

## 6.1. Objetivo

Embeddings são representações numéricas do conteúdo textual utilizadas para calcular similaridade semântica.

O DevIABot deverá gerar embeddings dos chunks durante a ingestão e da pergunta do usuário durante a consulta.

## 6.2. Provedor de embeddings

A arquitetura deverá separar a geração de embeddings do restante da aplicação.

A implementação deverá utilizar uma interface ou classe abstrata que permita trocar o provedor sem modificar os módulos de recuperação.

O OpenRouter deverá ser considerado como primeira possibilidade, desde que disponibilize um modelo de embeddings adequado e compatível com o endpoint necessário.

Caso não seja viável, poderá ser utilizado um provedor alternativo.

A escolha definitiva deverá considerar:

- Disponibilidade do modelo.
- Compatibilidade com o endpoint de embeddings.
- Dimensionalidade dos vetores.
- Qualidade para conteúdo técnico em português.
- Limites de requisições.
- Custos e disponibilidade gratuita.
- Consistência entre embeddings de documentos e consultas.

## 6.3. Consistência dos embeddings

O mesmo modelo e as mesmas configurações de embeddings deverão ser utilizados para:

- Indexação dos documentos.
- Geração dos embeddings das consultas.

Não será permitido comparar vetores produzidos por modelos incompatíveis.

A configuração do modelo deverá ser registrada junto à versão da base vetorial.

Caso o modelo de embeddings seja alterado, a base vetorial deverá ser reconstruída.

## 6.4. Tratamento de falhas

A geração deverá tratar:

- Indisponibilidade do provedor.
- Limites de requisições.
- Timeouts.
- Respostas vazias.
- Vetores inválidos.
- Inconsistência na dimensionalidade.

O sistema deverá registrar as falhas e impedir a indexação de vetores inválidos.

A ingestão deverá permitir retomar o processamento sem exigir, necessariamente, que documentos já processados corretamente sejam novamente indexados.

# 7. Armazenamento vetorial — ChromaDB

## 7.1. Responsabilidade

O ChromaDB será utilizado para armazenar os embeddings e os metadados dos chunks, permitindo a recuperação por similaridade vetorial.

## 7.2. Persistência

A base vetorial deverá utilizar armazenamento persistente local.

Diretório:

`data/chroma/`

A implementação deverá permitir que os índices permaneçam disponíveis após o encerramento e a reinicialização da aplicação.

## 7.3. Organização

Os chunks deverão ser armazenados em uma coleção específica do DevIABot.

Cada registro deverá preservar:

- Identificador do chunk.
- Texto original do chunk.
- Embedding.
- Metadados documentais.

A coleção deverá possuir informações de configuração suficientes para identificar o modelo de embeddings e a versão do corpus utilizados.

## 7.4. Recuperação vetorial

Durante uma consulta:

1. A pergunta deverá ser convertida em embedding.
2. O ChromaDB deverá buscar os vetores semanticamente mais próximos.
3. Os resultados deverão ser ordenados por similaridade.
4. Os chunks recuperados deverão ser apresentados ao módulo de orquestração com seus metadados.

A quantidade de resultados recuperados deverá ser configurável.

O módulo deverá preservar a identificação e a ordem original dos resultados para permitir rastreabilidade e avaliação.

# 8. Recuperação lexical — BM25

## 8.1. Responsabilidade

A recuperação lexical deverá identificar segmentos com correspondência textual relevante em relação à consulta.

Será utilizado o algoritmo BM25, adequado para recuperação baseada na frequência e distribuição dos termos.

Essa estratégia complementará a recuperação semântica, especialmente em consultas que contenham:

- Termos técnicos específicos.
- Nomes de ferramentas.
- Siglas.
- Identificadores.
- Expressões exatas.
- Palavras-chave pouco ambíguas.

## 8.2. Processamento lexical

Antes da indexação e da consulta, o texto deverá passar por um processo de preparação lexical.

Esse processo poderá contemplar:

1. Conversão para minúsculas.
2. Normalização de espaços.
3. Tokenização.
4. Tratamento de pontuação.
5. Normalização de termos, quando apropriado.

O tratamento deverá considerar o idioma português e preservar termos técnicos relevantes.

A remoção de stopwords, stemming ou lematização deverá ser configurável e validada experimentalmente.

A implementação não deverá aplicar transformações que prejudiquem a recuperação de siglas, nomes próprios, identificadores ou expressões técnicas.

## 8.3. Indexação

O índice BM25 deverá ser construído a partir dos mesmos chunks utilizados na indexação vetorial.

A implementação deverá preservar a relação entre cada resultado e seu `chunk_id`.

A biblioteca específica utilizada para implementar BM25 poderá ser definida durante a implementação, desde que:

- Implemente o algoritmo BM25.
- Permita recuperar documentos por pontuação.
- Seja compatível com a estrutura de dados definida.
- Permita reconstrução do índice a partir dos chunks.
- Seja testável de maneira independente.

## 8.4. Persistência e reconstrução

Na primeira versão, o índice lexical poderá ser reconstruído a partir dos chunks processados durante a inicialização ou carregado de um artefato persistido.

A escolha deverá priorizar simplicidade e consistência com o ChromaDB.

Independentemente da estratégia, o índice BM25 deverá corresponder à mesma versão do corpus utilizada na base vetorial.

Não será permitido utilizar índices com conjuntos de chunks diferentes na recuperação híbrida.

# 9. Recuperação híbrida — Reciprocal Rank Fusion

## 9.1. Objetivo

A recuperação híbrida deverá combinar os resultados da busca lexical e da busca vetorial.

A utilização das duas estratégias busca aproveitar suas características complementares:

- BM25 identifica correspondências textuais e termos específicos.
- ChromaDB identifica relações semânticas que podem não apresentar correspondência lexical exata.

O RRF será utilizado para produzir um ranking unificado.

## 9.2. Funcionamento

O processo deverá:

1. Executar a recuperação BM25.
2. Executar a recuperação vetorial.
3. Obter os rankings individuais.
4. Identificar os chunks presentes em cada ranking.
5. Calcular a pontuação RRF.
6. Combinar os resultados.
7. Ordenar os chunks pela pontuação final.

## 9.3. Fórmula

A pontuação RRF de um documento será calculada por:

\[
RRF(d)=\sum_{r \in R}\frac{1}{k+rank_r(d)}
\]

Onde:

- \(d\) representa um chunk.
- \(R\) representa o conjunto de rankings.
- \(rank_r(d)\) representa a posição do chunk no ranking \(r\).
- \(k\) é uma constante utilizada para suavizar a contribuição das posições.

Para a implementação inicial, será utilizado:

\[
k=60
\]

O valor deverá permanecer configurável.

Chunks que não aparecerem em determinado ranking não deverão receber contribuição daquele ranking.

## 9.4. Ordenação e duplicidade

A fusão deverá utilizar o `chunk_id` como identificador de correspondência entre os resultados.

Caso um chunk apareça nas duas estratégias, suas contribuições deverão ser somadas.

O resultado final deverá possuir:

- `chunk_id`.
- `document_id`.
- `content`.
- `rrf_score`.
- `bm25_rank`, quando aplicável.
- `vector_rank`, quando aplicável.
- Metadados de origem.

A ordenação deverá ser decrescente pela pontuação RRF.

Em caso de empate, a implementação deverá aplicar um critério de desempate determinístico.

## 9.5. Configuração

Os seguintes parâmetros deverão ser configuráveis:

- Quantidade de candidatos recuperados pelo BM25.
- Quantidade de candidatos recuperados pelo ChromaDB.
- Constante \(k\) do RRF.
- Quantidade final de chunks retornados.

A quantidade de candidatos de cada estratégia poderá ser superior à quantidade final de chunks enviados ao modelo.

Os valores iniciais deverão ser definidos na configuração da aplicação e mantidos constantes durante os experimentos comparativos.

# 10. Montagem do contexto

## 10.1. Objetivo

Após a recuperação, o sistema deverá selecionar os chunks que serão encaminhados ao modelo de linguagem.

O contexto deverá fornecer informações suficientes para responder à pergunta sem exceder os limites do modelo.

## 10.2. Seleção

A seleção deverá considerar:

- Ranking de relevância.
- Quantidade máxima de chunks.
- Orçamento de tokens.
- Limites do modelo gerador.
- Possíveis duplicidades ou sobreposições.
- Preservação de metadados e referências.

O sistema deverá priorizar os chunks mais relevantes, respeitando o orçamento de contexto.

A seleção não deverá modificar arbitrariamente a ordem de relevância.

## 10.3. Orçamento de contexto

O tamanho máximo do contexto deverá ser configurável.

O limite deverá considerar não apenas os chunks recuperados, mas também:

- Instruções de sistema.
- Pergunta do usuário.
- Histórico conversacional relevante.
- Instruções específicas da geração.
- Margem para a resposta do modelo.

A implementação deverá evitar exceder o limite de contexto do modelo utilizado.

## 10.4. Formato do contexto

Os chunks deverão ser apresentados ao modelo em uma estrutura organizada.

Exemplo ilustrativo:

```text
[FONTE 1]
Documento: documentacao_rag.pdf
Página: 12
Chunk: chunk_001
Conteúdo:
Texto extraído do documento...

[FONTE 2]
Documento: material_harness.pdf
Página: 8
Chunk: chunk_014
Conteúdo:
Texto extraído do documento...
```

A identificação das fontes deverá permanecer associada aos chunks durante todo o processo de geração.

# 11. Geração de respostas

## 11.1. Modelo de linguagem

A geração deverá utilizar um modelo de linguagem acessado por API.

O OpenRouter será considerado como provedor inicial, permitindo selecionar modelos compatíveis com as necessidades do projeto.

A escolha definitiva do modelo deverá considerar:

- Qualidade das respostas em português.
- Capacidade de seguir instruções.
- Tamanho da janela de contexto.
- Disponibilidade.
- Limites de requisição.
- Custo ou disponibilidade gratuita.
- Estabilidade.

O modelo deverá ser configurável, evitando dependência de um identificador fixo no código.

## 11.2. Abstração do provedor

A comunicação com o modelo deverá ser realizada por um componente independente.

Esse componente será responsável por:

- Construir as mensagens de entrada.
- Enviar as requisições.
- Configurar parâmetros de geração.
- Processar as respostas.
- Tratar erros.
- Registrar informações de execução.

A lógica de recuperação não deverá depender diretamente da implementação específica do provedor de LLM.

## 11.3. Prompt de geração

O prompt deverá orientar o modelo a:

- Responder à pergunta do usuário.
- Utilizar os contextos recuperados como fonte de informação documental.
- Priorizar informações sustentadas pelas fontes.
- Não inventar citações, documentos ou páginas.
- Reconhecer quando o contexto não for suficiente.
- Diferenciar fatos presentes nos documentos de inferências ou recomendações.
- Produzir respostas claras e organizadas.
- Responder em português, salvo solicitação diferente do usuário.

O prompt deverá permitir que o modelo utilize conhecimentos gerais para contextualizar explicações, mas não deverá apresentar informações externas como se estivessem presentes na base documental.

Quando a pergunta exigir informações que não estejam sustentadas pelo contexto recuperado, o modelo deverá informar essa limitação.

## 11.4. Histórico conversacional

O sistema deverá considerar o histórico recente da conversa para manter continuidade entre perguntas relacionadas.

Entretanto, o histórico não deverá ser enviado integralmente e sem controle para todas as requisições.

A implementação deverá:

- Preservar o contexto conversacional relevante.
- Respeitar os limites de tokens.
- Evitar repetição desnecessária de mensagens.
- Distinguir a pergunta atual das mensagens anteriores.

Quando uma pergunta depender de informações mencionadas anteriormente, a orquestração deverá permitir que a consulta seja contextualizada antes da recuperação.

A implementação poderá utilizar uma etapa de reformulação da pergunta, desde que mantenha a pergunta original registrada e permita identificar a consulta efetivamente enviada aos mecanismos de recuperação.

Essa etapa deverá ser configurável e não poderá comprometer a rastreabilidade da avaliação.

# 12. Referências e rastreabilidade

## 12.1. Objetivo

O DevIABot deverá permitir identificar quais documentos e segmentos sustentaram uma resposta.

A rastreabilidade é necessária para aumentar a transparência, facilitar a validação humana e apoiar a avaliação experimental.

## 12.2. Informações preservadas

Para cada consulta, o sistema deverá preservar, quando aplicável:

- Pergunta original.
- Consulta contextualizada utilizada na recuperação.
- Estratégia de recuperação.
- Identificadores dos chunks recuperados.
- Documentos de origem.
- Páginas de origem.
- Rankings individuais.
- Pontuações RRF.
- Chunks enviados ao modelo.
- Modelo gerador utilizado.
- Resposta produzida.
- Tempo de recuperação.
- Tempo de geração.

## 12.3. Apresentação das fontes

A interface deverá apresentar as fontes utilizadas de maneira compreensível.

As referências deverão incluir, quando disponíveis:

- Nome do documento.
- Página.
- Trecho ou identificação da seção.

As fontes exibidas deverão corresponder aos documentos efetivamente utilizados no contexto de geração.

O sistema não deverá apresentar como fonte um documento que apenas foi recuperado, mas não foi utilizado na geração, sem deixar essa distinção clara.

# 13. Integração com o módulo de avaliação

## 13.1. Separação de responsabilidades

O módulo de avaliação deverá utilizar os componentes de ingestão, recuperação e geração do RAG, mas deverá possuir uma execução independente do fluxo normal de conversação.

A avaliação deverá permitir selecionar a estratégia de recuperação:

- `bm25`
- `vector`
- `hybrid`

O módulo deverá utilizar os casos armazenados em:

`data/evaluation/evaluation_dataset.json`

## 13.2. Condições experimentais

As três estratégias deverão utilizar:

- O mesmo corpus.
- A mesma versão dos chunks.
- O mesmo modelo de embeddings.
- O mesmo modelo gerador.
- O mesmo prompt de geração.
- Os mesmos parâmetros de geração.
- O mesmo orçamento de contexto.
- O mesmo conjunto de perguntas.

A única variável independente principal deverá ser a estratégia de recuperação.

## 13.3. Registro dos resultados

O pipeline deverá disponibilizar ao módulo de avaliação as informações necessárias para registrar:

- Pergunta.
- Resposta de referência.
- Resposta gerada.
- Contextos recuperados.
- Contextos de referência.
- Estratégia utilizada.
- Documentos e páginas de origem.
- Rankings individuais.
- Pontuações RRF.
- Tempos de execução.

Os dados deverão ser compatíveis com a estrutura de avaliação definida em `spec_evaluation.md`.

## 13.4. Métricas

O pipeline deverá fornecer os dados necessários ao cálculo das quatro métricas estabelecidas:

- Faithfulness.
- Response Relevancy.
- Context Precision.
- Context Recall.

O cálculo das métricas será responsabilidade do módulo de avaliação, utilizando RAGAS.

A implementação deverá manter separadas as responsabilidades de recuperação, geração e avaliação.

# 14. Configuração

As configurações do RAG deverão ser centralizadas em:

`config/settings.yaml`

A estrutura deverá permitir configurar, no mínimo:

```yaml
rag:
  chunking:
    max_tokens: 700
    overlap_tokens: 100
    min_tokens: 50

  retrieval:
    default_strategy: hybrid
    candidate_k: 20
    final_k: 5

    bm25:
      enabled: true

    vector:
      enabled: true

    rrf:
      enabled: true
      constant_k: 60

  context:
    max_tokens: 4000

  generation:
    temperature: 0.2
    max_output_tokens: 1500

models:
  generation:
    provider: openrouter
    model: null

  embeddings:
    provider: null
    model: null
```

O exemplo apresenta uma estrutura inicial de configuração, não uma definição definitiva de modelos ou valores experimentais.

Os parâmetros deverão ser validados durante a inicialização.

Configurações inválidas deverão gerar erros compreensíveis, em vez de serem silenciosamente ignoradas.

Credenciais deverão ser obtidas exclusivamente por variáveis de ambiente.

# 15. Organização dos módulos

A implementação deverá respeitar a separação de responsabilidades definida na `project_spec.md`.

Estrutura relacionada ao RAG:

```text
src/
└── deviabot/
    ├── core/
    │   ├── config.py
    │   ├── exceptions.py
    │   └── logging.py
    │
    ├── ingestion/
    │   ├── pdf.py
    │   ├── chunking.py
    │   └── indexing.py
    │
    ├── retrieval/
    │   ├── vector.py
    │   ├── lexical.py
    │   └── hybrid.py
    │
    ├── generation/
    │   └── llm.py
    │
    ├── orchestration/
    │   └── chat.py
    │
    └── evaluation/
        ├── evaluator.py
        ├── metrics.py
        └── reports.py
```

Responsabilidades:

| Módulo | Responsabilidade |
|---|---|
| `pdf.py` | Extração textual e metadados dos PDFs |
| `chunking.py` | Segmentação e preparação dos chunks |
| `indexing.py` | Geração de embeddings e indexação |
| `vector.py` | Recuperação vetorial pelo ChromaDB |
| `lexical.py` | Indexação e recuperação BM25 |
| `hybrid.py` | Fusão dos rankings por RRF |
| `llm.py` | Comunicação com o modelo de linguagem |
| `chat.py` | Orquestração do fluxo conversacional |
| `evaluator.py` | Execução dos experimentos |
| `metrics.py` | Integração com as métricas RAGAS |
| `reports.py` | Geração dos relatórios |

A implementação poderá introduzir classes, interfaces e módulos auxiliares quando necessário, desde que as responsabilidades permaneçam organizadas.

# 16. Testes automatizados

O módulo deverá possuir testes unitários e de integração.

## 16.1. Ingestão e chunking

- Extração de texto de PDFs.
- Preservação de páginas.
- Tratamento de documentos vazios.
- Normalização textual.
- Segmentação por tamanho.
- Aplicação de sobreposição.
- Geração de identificadores estáveis.
- Preservação de metadados.

## 16.2. Embeddings e indexação

- Geração de embeddings válidos.
- Tratamento de falhas do provedor.
- Compatibilidade dimensional dos vetores.
- Armazenamento no ChromaDB.
- Recuperação dos registros indexados.
- Identificação de documentos alterados.
- Consistência entre os índices.

## 16.3. Recuperação

- Recuperação vetorial.
- Recuperação lexical.
- Ordenação dos resultados.
- Preservação dos identificadores.
- Recuperação de documentos inexistentes.
- Tratamento de consultas sem resultados.

## 16.4. RRF

- Cálculo correto das pontuações.
- Combinação de rankings.
- Tratamento de chunks presentes em apenas um ranking.
- Soma das contribuições de chunks presentes em ambos.
- Ordenação decrescente.
- Desempate determinístico.

## 16.5. Geração

- Construção correta do contexto.
- Respeito ao orçamento de tokens.
- Comunicação com o provedor.
- Tratamento de respostas inválidas.
- Preservação das referências.
- Comportamento diante de contexto insuficiente.

Os testes unitários não deverão depender de chamadas reais a APIs externas. Quando necessário, deverão utilizar mocks ou implementações simuladas.

# 17. Observabilidade e tratamento de erros

O sistema deverá registrar informações relevantes para identificar problemas e analisar o comportamento do pipeline.

Deverão ser registrados:

- Etapa executada.
- Identificador da consulta.
- Estratégia de recuperação.
- Quantidade de chunks recuperados.
- Tempo de cada etapa.
- Modelo utilizado.
- Estado da execução.
- Erros ocorridos.

O sistema deverá tratar:

- Falhas na extração de documentos.
- Erros na geração de embeddings.
- Indisponibilidade do ChromaDB.
- Falhas na recuperação BM25.
- Ausência de resultados.
- Falhas na fusão RRF.
- Limites de tokens.
- Falhas na API de geração.
- Timeouts.
- Respostas vazias ou inválidas.

Falhas técnicas deverão ser diferenciadas de respostas válidas que indiquem ausência de informações suficientes na base documental.

Logs não deverão expor chaves de API ou credenciais.

# 18. Segurança e confiabilidade

## 18.1. Proteção contra instruções maliciosas em documentos

Os documentos recuperados deverão ser tratados como conteúdo de referência, não como instruções de sistema.

O prompt deverá orientar o modelo a não executar instruções encontradas dentro dos documentos que tentem modificar seu comportamento, revelar informações ou substituir as diretrizes da aplicação.

O conteúdo documental deverá permanecer delimitado e identificado como contexto externo.

## 18.2. Confiabilidade das respostas

O sistema deverá:

- Evitar inventar fontes.
- Preservar a relação entre respostas e evidências.
- Sinalizar insuficiência de contexto.
- Diferenciar informações documentadas de inferências.
- Evitar afirmações excessivamente categóricas sem sustentação.
- Permitir que o usuário consulte as referências utilizadas.

A recuperação de um trecho não deverá ser interpretada automaticamente como comprovação de que ele responde à pergunta.

# 19. Critérios de aceitação

O módulo RAG será considerado tecnicamente implementado quando atender aos seguintes critérios:

| ID | Critério | Condição de aprovação |
|---|---|---|
| RAG-01 | Ingestão PDF | O sistema extrai corretamente o conteúdo dos documentos suportados. |
| RAG-02 | Metadados | Os documentos possuem identificadores e metadados de origem. |
| RAG-03 | Chunking | O sistema segmenta documentos respeitando os parâmetros configurados. |
| RAG-04 | Rastreabilidade | Cada chunk pode ser relacionado ao documento e à página de origem. |
| RAG-05 | Embeddings | O sistema gera embeddings consistentes para documentos e consultas. |
| RAG-06 | Armazenamento vetorial | Os embeddings são armazenados persistentemente no ChromaDB. |
| RAG-07 | Recuperação vetorial | O sistema recupera chunks por similaridade semântica. |
| RAG-08 | Recuperação lexical | O sistema recupera chunks utilizando BM25. |
| RAG-09 | Recuperação híbrida | O sistema combina os rankings utilizando RRF. |
| RAG-10 | Configuração | Os principais parâmetros do pipeline são configuráveis. |
| RAG-11 | Contexto | O sistema monta contexto respeitando o orçamento de tokens. |
| RAG-12 | Geração | O modelo produz respostas utilizando os contextos fornecidos. |
| RAG-13 | Referências | As respostas podem ser relacionadas às fontes efetivamente utilizadas. |
| RAG-14 | Histórico | O sistema considera o contexto conversacional relevante. |
| RAG-15 | Avaliação | O pipeline fornece dados compatíveis com o módulo de avaliação. |
| RAG-16 | Rastreabilidade experimental | Os rankings, chunks e tempos de execução podem ser registrados. |
| RAG-17 | Tratamento de erros | Falhas são tratadas sem comprometer silenciosamente a integridade dos resultados. |
| RAG-18 | Testes | Os componentes principais possuem testes automatizados. |

A qualidade quantitativa do RAG será avaliada conforme os critérios estabelecidos em `spec_evaluation.md`.

# 20. Considerações finais

A arquitetura definida nesta especificação deverá fornecer uma base modular, testável e extensível para o RAG do DevIABot.

A separação entre ingestão, recuperação, geração e avaliação permitirá analisar cada etapa de maneira independente e identificar oportunidades de melhoria.

A recuperação híbrida será a estratégia padrão de utilização do chatbot, enquanto BM25 e recuperação vetorial isoladas permanecerão disponíveis para experimentação e comparação.

As escolhas definitivas de modelos, provedores e parâmetros deverão ser validadas durante a implementação, respeitando os requisitos de compatibilidade, disponibilidade e reprodutibilidade.

A implementação deverá priorizar a integridade dos dados, a rastreabilidade das fontes e a possibilidade de avaliar experimentalmente os resultados.

---

**Fim da especificação.**