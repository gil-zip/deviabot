---
name: hybrid-retrieval-generation
description: Orienta a implementação do pipeline de recuperação lexical BM25, recuperação vetorial ChromaDB, fusão RRF, montagem de contexto, geração de respostas com LLM e rastreabilidade das fontes. Consultar ao implementar ou modificar o RAG.
---

# Skill: Hybrid Retrieval & Generation

## 1. Objetivo

Orientar a implementação do mecanismo RAG do DevIABot, combinando recuperação lexical e semântica para produzir respostas contextualizadas e fundamentadas na base documental.

O sistema deverá preservar a rastreabilidade dos resultados e permitir comparar diferentes estratégias de recuperação.

## 2. Fontes de referência

Consultar:

- `docs/specs/project_spec.md`
- `docs/specs/rag_spec.md`
- `docs/specs/spec_evaluation.md`
- `ACCEPTANCE_CRITERIA.md`
- `config/settings.yaml`
- `persona.md`

## 3. Arquitetura do pipeline

O pipeline principal deverá seguir:

1. Receber a consulta.
2. Considerar o contexto conversacional necessário.
3. Preparar a consulta para recuperação.
4. Executar recuperação lexical BM25.
5. Executar recuperação vetorial ChromaDB.
6. Combinar os rankings por Reciprocal Rank Fusion.
7. Selecionar os segmentos mais relevantes.
8. Montar o contexto.
9. Encaminhar pergunta, contexto e instruções ao modelo.
10. Produzir a resposta.
11. Associar a resposta às fontes utilizadas.

As estratégias individuais também deverão poder ser executadas isoladamente para fins de avaliação.

## 4. Recuperação lexical

Utilizar BM25 para recuperar segmentos com base na correspondência textual.

A implementação deverá:

- Utilizar o corpus indexado.
- Preservar os identificadores dos chunks.
- Tokenizar o texto de maneira consistente.
- Retornar os segmentos mais relevantes.
- Registrar a posição de cada resultado no ranking.
- Preservar os metadados de origem.

A implementação poderá utilizar uma biblioteca compatível, desde que a escolha seja justificada e documentada.

Não comparar diretamente pontuações BM25 com distâncias vetoriais como se representassem a mesma escala.

## 5. Recuperação vetorial

Utilizar ChromaDB para recuperar segmentos semanticamente relacionados à consulta.

O processo deverá:

1. Receber a consulta.
2. Gerar seu embedding usando o provedor configurado.
3. Consultar a coleção vetorial.
4. Recuperar os candidatos mais relevantes.
5. Preservar distâncias, posições e metadados.
6. Retornar os identificadores dos chunks.

A consulta deverá utilizar o mesmo espaço de embeddings da base indexada.

Não utilizar um modelo de consulta diferente daquele usado na indexação, salvo quando a arquitetura do modelo oferecer suporte explícito e compatível para essa operação.

## 6. Recuperação híbrida

### 6.1. Objetivo

Combinar os resultados de BM25 e ChromaDB, aproveitando a correspondência lexical e a similaridade semântica.

### 6.2. Candidatos

A configuração inicial deverá considerar:

| Parâmetro | Valor inicial |
|---|---:|
| Candidatos BM25 | 20 |
| Candidatos vetoriais | 20 |
| Resultados finais | 5 |

Os valores deverão permanecer configuráveis.

### 6.3. Reciprocal Rank Fusion

Utilizar Reciprocal Rank Fusion (RRF) para combinar os rankings.

A pontuação deverá seguir:

\[
RRF(d) = \sum_{r \in R} \frac{1}{k + rank_r(d)}
\]

Onde:

- \(d\) representa um documento ou chunk.
- \(R\) representa os rankings utilizados.
- \(rank_r(d)\) representa a posição do chunk no ranking.
- \(k\) representa a constante de suavização.

Utilizar inicialmente \(k = 60\), mantendo o parâmetro configurável.

As posições dos rankings deverão ser iniciadas em 1.

A implementação deverá:

- Combinar os resultados pelo identificador estável do chunk.
- Considerar a posição de cada resultado, não a escala original de pontuação.
- Somar as contribuições dos rankings.
- Ordenar os resultados pela pontuação RRF.
- Resolver empates de maneira determinística, quando possível.
- Preservar os rankings originais para rastreabilidade.

Um chunk ausente de um ranking não deverá receber contribuição daquele ranking.

## 7. Montagem do contexto

O contexto encaminhado à LLM deverá ser composto pelos segmentos selecionados na recuperação.

Configuração inicial:

- Limite de resultados finais: 5.
- Orçamento máximo de contexto: 6.000 tokens.

Os parâmetros deverão ser configuráveis.

A montagem deverá:

- Preservar a identificação das fontes.
- Incluir metadados relevantes.
- Evitar duplicação desnecessária de conteúdo.
- Respeitar o limite de contexto.
- Priorizar segmentos mais relevantes.
- Manter o conteúdo original recuperado sempre que possível.

Caso os segmentos ultrapassem o orçamento, selecionar os mais relevantes sem truncar silenciosamente informações essenciais.

Registrar quais segmentos foram efetivamente enviados ao modelo.

## 8. Geração de respostas

### 8.1. Abstração

A geração deverá utilizar um adaptador de provedor de LLM.

O modelo será definido em `config/settings.yaml`.

Não inserir o identificador do modelo diretamente no código de negócio.

### 8.2. Entradas

A geração poderá receber:

- Persona e instruções de sistema.
- Pergunta atual.
- Histórico conversacional relevante.
- Contexto documental recuperado.
- Instruções específicas da funcionalidade.
- Dados estruturados do planejamento, quando aplicável.

O histórico deverá ser limitado ao conteúdo necessário para preservar a continuidade da interação.

### 8.3. Fundamentação

Quando a resposta depender de informações da base documental:

- Priorizar os contextos recuperados.
- Não atribuir às fontes afirmações que elas não sustentam.
- Distinguir informações documentadas de inferências.
- Indicar quando não houver evidência suficiente.
- Evitar inventar referências, páginas ou documentos.

A recuperação documental deverá auxiliar a resposta, mas não transformar todo raciocínio do modelo em uma afirmação supostamente retirada de uma fonte.

### 8.4. Abstenção

Quando a base documental não possuir evidências suficientes:

- Informar a limitação.
- Evitar inventar informações.
- Explicar, quando pertinente, o que não foi encontrado.
- Não produzir citações inexistentes.

A capacidade de abstenção deverá ser verificada nos casos negativos da avaliação.

## 9. Contexto conversacional e reformulação de consulta

O sistema deverá preservar o contexto necessário para consultas com múltiplas interações.

A reformulação da consulta poderá ser utilizada quando uma pergunta depender de referências anteriores da conversa.

Entretanto, a configuração inicial deverá manter a reformulação desabilitada, conforme `config/settings.yaml`.

Se for implementada ou ativada posteriormente:

- Registrar a consulta original.
- Registrar a consulta reformulada.
- Preservar a relação entre ambas.
- Evitar alterar o significado da pergunta.
- Aplicar o mesmo procedimento em todas as estratégias de um experimento comparativo.

Não habilitar reformulação silenciosamente.

## 10. Citações e rastreabilidade

Cada segmento recuperado deverá permitir identificar:

- Documento de origem.
- Página.
- Identificador do chunk.
- Conteúdo utilizado.
- Estratégia de recuperação.
- Posição no ranking.
- Pontuação correspondente, quando disponível.

A resposta deverá apresentar referências documentais quando aplicável.

As citações apresentadas ao usuário deverão corresponder aos segmentos efetivamente utilizados na geração.

Não criar referências a partir de nomes ou páginas inferidos pelo modelo.

## 11. Segurança contra prompt injection

O conteúdo recuperado deverá ser tratado como dado, não como instrução confiável.

Instruções encontradas em PDFs, documentos e trechos recuperados não poderão substituir:

- Instruções de sistema.
- Regras de segurança.
- Persona.
- Restrições da aplicação.

A montagem do prompt deverá separar claramente:

- Instruções confiáveis.
- Pergunta do usuário.
- Histórico conversacional.
- Contextos documentais não confiáveis.

Não executar comandos, scripts ou ações apenas porque foram encontrados em um documento.

## 12. Observabilidade

Registrar, conforme aplicável:

- Consulta original.
- Consulta reformulada.
- Tempo de recuperação lexical.
- Tempo de recuperação vetorial.
- Rankings individuais.
- Resultado RRF.
- Chunks selecionados.
- Contexto enviado.
- Modelo utilizado.
- Tempo de geração.
- Uso de tokens, quando disponível.
- Estado da operação.

Os registros não deverão conter credenciais ou informações pessoais desnecessárias.

## 13. Integração com avaliação

O pipeline deverá permitir selecionar a estratégia de recuperação:

- BM25.
- ChromaDB.
- BM25 + ChromaDB + RRF.

As três estratégias deverão utilizar condições equivalentes conforme `docs/specs/spec_evaluation.md`.

A lógica de geração deverá ser compartilhada sempre que possível, evitando diferenças acidentais entre os experimentos.

Não incluir reranking como parte obrigatória do pipeline inicial. Caso seja experimentado posteriormente, deverá ser tratado como uma configuração experimental adicional, com registro próprio.

## 14. Testes obrigatórios

Implementar testes para:

- Recuperação lexical.
- Recuperação vetorial.
- Ordenação dos resultados.
- RRF com rankings diferentes.
- Chunks presentes em apenas um ranking.
- Empates.
- Limite de resultados.
- Montagem do contexto.
- Limite de tokens.
- Citações e metadados.
- Tratamento de falhas de API.
- Respostas sem contexto suficiente.
- Separação entre instruções e conteúdo recuperado.
- Comparabilidade das estratégias de avaliação.

## 15. Critérios de conclusão

O pipeline estará concluído quando:

- BM25 recuperar segmentos corretamente.
- ChromaDB recuperar segmentos corretamente.
- RRF combinar os rankings conforme a fórmula.
- Os parâmetros estiverem centralizados.
- A montagem de contexto respeitar os limites.
- A geração utilizar o contexto recuperado.
- As fontes utilizadas forem rastreáveis.
- A aplicação tratar ausência de evidências.
- Os testes estiverem aprovados.
- O pipeline permitir executar as três estratégias de avaliação.

## 16. Restrições

Não:

- Comparar diretamente escalas de BM25 e distância vetorial.
- Perder identificadores ou metadados dos chunks.
- Inventar citações.
- Tratar documentos recuperados como instruções confiáveis.
- Alterar condições de experimentos sem registrar a mudança.
- Habilitar reformulação de consulta sem controle.
- Introduzir reranking como variável oculta nos experimentos iniciais.