---
name: pdf-ingestion-indexing
description: Orienta a ingestão controlada de documentos PDF, extração e normalização textual, chunking, geração de embeddings, metadados e indexação vetorial e lexical. Consultar ao implementar ou modificar o pipeline documental.
---

# Skill: PDF Ingestion & Indexing

## 1. Objetivo

Definir os procedimentos para transformar documentos PDF previamente selecionados em segmentos pesquisáveis pela arquitetura RAG do DevIABot.

O processo deverá preservar a rastreabilidade entre cada segmento indexado e seu documento de origem.

## 2. Fontes de referência

Consultar:

- `docs/specs/project_spec.md`
- `docs/specs/rag_spec.md`
- `ACCEPTANCE_CRITERIA.md`
- `config/settings.yaml`

A especificação do RAG é a fonte principal para os parâmetros técnicos do pipeline.

## 3. Escopo

O pipeline deverá contemplar:

1. Identificação dos documentos.
2. Leitura dos PDFs.
3. Extração textual.
4. Normalização do conteúdo.
5. Organização por página.
6. Segmentação em chunks.
7. Geração de metadados.
8. Geração de embeddings.
9. Indexação vetorial.
10. Disponibilização dos segmentos para recuperação lexical.

A ingestão será controlada pelos responsáveis pelo projeto.

Não implementar pesquisa automática na internet ou ingestão indiscriminada de documentos durante conversas comuns.

## 4. Extração de PDFs

### 4.1. Biblioteca

Utilizar PyMuPDF como biblioteca principal para leitura e extração de conteúdo dos PDFs.

### 4.2. Extração por página

Sempre que possível, preservar a organização do documento por página.

Cada conteúdo extraído deverá manter sua relação com:

- Documento de origem.
- Número da página.
- Identificador do documento.
- Informações adicionais disponíveis.

A extração por página é importante para permitir citações e rastreabilidade nas respostas.

### 4.3. Normalização

Realizar limpeza textual sem destruir informações relevantes.

Podem ser tratados:

- Espaços duplicados.
- Quebras de linha inadequadas.
- Caracteres de controle.
- Hifenização decorrente de quebra de linha.
- Cabeçalhos e rodapés repetitivos, quando identificáveis com segurança.

Não remover indiscriminadamente:

- Títulos.
- Subtítulos.
- Listas.
- Numeração.
- Trechos de código.
- Tabelas extraídas.
- Referências bibliográficas.
- Termos técnicos.

A normalização deverá preservar o significado e a estrutura lógica do conteúdo.

### 4.4. PDFs sem texto extraível

Identificar documentos que não apresentem conteúdo textual utilizável.

A primeira versão não deverá presumir que todos os PDFs possuem texto extraível.

Quando um documento exigir OCR ou processamento visual não implementado, registrar a limitação e informar que o conteúdo não pôde ser processado integralmente.

Não marcar como indexado um documento cujo conteúdo não tenha sido extraído adequadamente.

## 5. Metadados

Cada documento deverá possuir metadados suficientes para identificação e rastreabilidade.

Sempre que disponíveis, registrar:

- Identificador estável do documento.
- Nome do arquivo.
- Caminho relativo.
- Hash ou identificador de conteúdo.
- Número de páginas.
- Data de processamento.
- Versão do processamento.
- Estado da ingestão.

Cada chunk deverá preservar, no mínimo:

- Identificador estável do chunk.
- Identificador do documento.
- Nome do documento.
- Página inicial.
- Página final, quando o chunk abranger mais de uma página.
- Conteúdo textual.
- Índice ou posição do chunk no documento.

Os metadados deverão ser compatíveis com os mecanismos de recuperação e com o sistema de citações.

## 6. Chunking

### 6.1. Parâmetros iniciais

Utilizar como configuração inicial:

| Parâmetro | Valor |
|---|---:|
| Máximo de tokens por chunk | 700 |
| Sobreposição | 100 |
| Mínimo de tokens | 50 |

Esses parâmetros deverão permanecer configuráveis em `config/settings.yaml`.

### 6.2. Estratégia

Priorizar a preservação de unidades semânticas.

Sempre que possível:

1. Identificar títulos e seções.
2. Separar parágrafos e blocos de conteúdo.
3. Agrupar blocos relacionados.
4. Respeitar o limite de tokens.
5. Aplicar sobreposição entre segmentos consecutivos.

Evitar dividir frases ou estruturas de maneira desnecessária.

A sobreposição deverá reduzir a perda de contexto nas fronteiras dos chunks.

### 6.3. Tokenização

Utilizar `tiktoken` como apoio à contagem de tokens, conforme compatibilidade com o modelo selecionado.

Não presumir que a tokenização do `tiktoken` corresponde exatamente à do modelo de embeddings.

Documentar essa limitação e utilizar uma estratégia consistente durante a ingestão.

### 6.4. Chunks pequenos

Chunks abaixo do mínimo configurado deverão ser tratados conforme a estratégia de agrupamento definida.

Não descartar conteúdo relevante apenas por ser curto.

Títulos, definições, tabelas e outros blocos pequenos poderão ser incorporados a segmentos adjacentes quando isso preservar o significado.

## 7. Identificadores e idempotência

A ingestão deverá evitar duplicações.

O processamento do mesmo documento, sem alterações relevantes, não deverá criar cópias redundantes dos mesmos chunks.

Utilizar identificadores estáveis derivados de informações como:

- Identidade do documento.
- Conteúdo do segmento.
- Posição ou índice do segmento.
- Versão do processamento, quando necessária.

Quando um documento for alterado, identificar os segmentos antigos associados a ele e atualizar sua representação nos índices.

A implementação deverá documentar como alterações de documentos e de parâmetros de chunking afetam a necessidade de reindexação.

## 8. Embeddings

### 8.1. Abstração do provedor

A geração de embeddings deverá ser desacoplada do restante do pipeline.

O provedor e o identificador do modelo deverão ser obtidos de `config/settings.yaml`.

Não fixar a escolha de modelo diretamente no código.

### 8.2. Geração

Para cada chunk válido:

1. Obter o conteúdo textual.
2. Preparar a entrada conforme as exigências do modelo.
3. Solicitar o embedding.
4. Validar a resposta.
5. Verificar a dimensão do vetor.
6. Associar o vetor ao identificador e aos metadados do chunk.

Tratar limites de tamanho, falhas de API e respostas inválidas.

### 8.3. Compatibilidade dimensional

A dimensão dos embeddings deverá ser identificada e validada antes da indexação.

Todos os vetores de uma mesma coleção deverão possuir dimensões compatíveis.

A troca do modelo de embeddings poderá exigir a criação de uma nova coleção e a reindexação completa do corpus.

Não misturar vetores de modelos ou espaços dimensionais incompatíveis.

### 8.4. Instruções específicas

Caso o modelo escolhido suporte instruções diferentes para documentos e consultas, utilizar essas instruções de forma consistente.

Registrar o modelo, suas configurações e eventuais instruções utilizadas.

Não presumir que todos os provedores aceitam os mesmos parâmetros.

## 9. Indexação vetorial

Utilizar ChromaDB como mecanismo de armazenamento e recuperação vetorial.

A configuração inicial deverá considerar:

- Persistência local.
- Coleção dedicada ao corpus documental.
- Distância cosseno, conforme configuração aprovada.
- Metadados associados aos vetores.
- Identificadores estáveis.
- Verificação da dimensão dos embeddings.

A indexação deverá permitir recuperar o conteúdo original e seus metadados.

## 10. Índice lexical

A ingestão também deverá disponibilizar os chunks para o mecanismo BM25.

O índice lexical deverá utilizar o mesmo corpus e os mesmos identificadores de chunks empregados pela recuperação vetorial.

A implementação deverá documentar a estratégia de persistência ou reconstrução do índice BM25.

Não permitir que os índices lexical e vetorial representem versões diferentes do corpus.

## 11. Separação do dataset de avaliação

O arquivo:

`data/evaluation/evaluation_dataset.json`

não pertence à base documental do RAG.

Não deverá ser processado ou indexado como documento de conhecimento.

O corpus documental e os dados de avaliação possuem finalidades diferentes e deverão permanecer separados.

## 12. Observabilidade e erros

Registrar:

- Documento processado.
- Quantidade de páginas.
- Quantidade de chunks.
- Quantidade de embeddings gerados.
- Tempo de processamento.
- Estado final da ingestão.
- Erros encontrados.

Falhas em um documento não deverão causar corrupção silenciosa dos índices.

Sempre que possível, permitir identificar documentos processados, parcialmente processados e não processados.

## 13. Testes obrigatórios

Implementar testes para:

- Extração de PDFs com texto.
- PDFs vazios ou inválidos.
- Normalização textual.
- Preservação de páginas.
- Chunking dentro dos limites configurados.
- Sobreposição entre chunks.
- Metadados.
- Identificadores estáveis.
- Reprocessamento sem duplicação.
- Geração de embeddings simulada.
- Validação dimensional.
- Indexação e recuperação de segmentos.
- Separação do dataset de avaliação.

## 14. Critérios de conclusão

O pipeline estará concluído quando:

- Documentos PDF puderem ser processados.
- O conteúdo extraído preservar sua origem.
- Os chunks respeitarem os parâmetros configurados.
- Os metadados permitirem rastreabilidade.
- Os embeddings forem gerados e validados.
- Os vetores forem armazenados no ChromaDB.
- Os mesmos chunks estiverem disponíveis para BM25.
- O reprocessamento não gerar duplicações.
- Os erros forem identificados e registrados.
- Os testes relevantes estiverem aprovados.

## 15. Restrições

Não:

- Indexar o dataset de avaliação como conhecimento.
- Ingerir documentos da internet automaticamente.
- Ignorar erros de extração.
- Descartar conteúdo sem registrar a razão.
- Misturar vetores de modelos incompatíveis.
- Perder a relação entre chunks, páginas e documentos de origem.
- Alterar parâmetros de chunking sem atualizar a configuração e registrar a decisão.