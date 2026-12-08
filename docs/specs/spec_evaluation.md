# spec_evaluation.md
## Especificação de Avaliação e Qualidade do RAG

**Projeto:** DevIABot  
**Documento relacionado:** `docs/specs/rag_spec.md`

---

## 1. Objetivo

Definir a metodologia, os procedimentos, as métricas e os critérios necessários para avaliar a qualidade do sistema Retrieval-Augmented Generation (RAG) do DevIABot.

A avaliação deverá verificar tanto a qualidade da recuperação de informações quanto a qualidade das respostas produzidas pelo modelo de linguagem, permitindo identificar limitações, comparar estratégias de recuperação e orientar melhorias no sistema.

Será utilizado o framework RAGAS como ferramenta principal para avaliação automatizada, complementado por testes funcionais e inspeção humana de amostras.

Os resultados deverão ser registrados de maneira estruturada e apresentados em um relatório HTML consolidado, acompanhado dos dados brutos das execuções.

## 2. Escopo

A avaliação abrangerá o pipeline RAG do DevIABot, desde a recuperação dos documentos até a geração das respostas.

Estão contemplados:

- Avaliação da recuperação lexical utilizando BM25.
- Avaliação da recuperação semântica utilizando ChromaDB.
- Avaliação da recuperação híbrida utilizando BM25, ChromaDB e Reciprocal Rank Fusion (RRF).
- Avaliação da fidelidade e relevância das respostas geradas.
- Comparação experimental entre as estratégias de recuperação.
- Registro de métricas, tempos de execução e evidências recuperadas.
- Avaliação complementar de perguntas sem resposta disponível.
- Geração de relatórios e análise dos resultados.

A avaliação utilizará exclusivamente os documentos previamente disponibilizados e indexados na base de conhecimento do DevIABot.

Não fazem parte do escopo inicial o treinamento ou fine-tuning de modelos, a comparação sistemática entre diferentes provedores de LLM ou a avaliação de agentes autônomos completos.

## 3. Metodologia de avaliação

A metodologia será baseada em experimentos controlados, utilizando um conjunto fixo de perguntas e respostas de referência.

### 3.1. Estratégias de recuperação

Serão avaliadas três estratégias:

**Experimento A — Recuperação lexical (BM25)**

Utiliza correspondência de termos e relevância lexical para identificar os segmentos mais relacionados à consulta.

**Experimento B — Recuperação semântica (ChromaDB)**

Utiliza embeddings e similaridade vetorial para recuperar segmentos semanticamente relacionados à consulta.

**Experimento C — Recuperação híbrida (BM25 + ChromaDB + RRF)**

Combina os resultados das recuperações lexical e semântica por meio do Reciprocal Rank Fusion, produzindo um ranking unificado de segmentos.

### 3.2. Condições de comparação

Os três experimentos deverão utilizar:

- O mesmo corpus documental.
- A mesma versão da base indexada.
- O mesmo conjunto de perguntas.
- A mesma estratégia de chunking.
- Os mesmos parâmetros de geração.
- O mesmo modelo gerador.
- O mesmo prompt de geração.
- O mesmo limite de contexto fornecido à LLM.
- O mesmo procedimento de avaliação.

O número máximo de chunks recuperados deverá ser equivalente entre as estratégias, assim como o orçamento máximo de tokens destinado ao contexto.

Quando necessário, os resultados deverão ser truncados ou selecionados respeitando esse orçamento, sem alterar arbitrariamente a ordem de relevância.

A comparação deverá alterar somente a estratégia de recuperação.

### 3.3. Perspectivas de avaliação

A avaliação será dividida em duas perspectivas complementares:

**A. Avaliação da recuperação**

Verificar a relevância, a ordenação e a cobertura das informações recuperadas.

**B. Avaliação da geração**

Verificar a fidelidade e a relevância das respostas produzidas a partir dos contextos recuperados.

As duas perspectivas deverão ser analisadas separadamente e em conjunto, permitindo identificar se eventuais problemas estão relacionados à recuperação ou à geração.

## 4. Métricas de avaliação

Será utilizado o framework RAGAS para calcular quatro métricas principais.

### 4.1. Faithfulness (Fidelidade)

Avalia se as afirmações presentes na resposta gerada são sustentadas pelas informações presentes nos contextos recuperados.

**Objetivo:** identificar respostas que contenham informações não fundamentadas nas evidências fornecidas ao modelo.

**Componente avaliado:** geração.

### 4.2. Response Relevancy (Relevância da resposta)

Avalia o quanto a resposta gerada é relevante e adequada à pergunta original do usuário.

**Objetivo:** verificar se o conteúdo produzido atende efetivamente à solicitação realizada.

**Componente avaliado:** geração.

### 4.3. Context Precision (Precisão do contexto)

Avalia a capacidade do mecanismo de recuperação de posicionar os segmentos relevantes nas primeiras posições do conjunto recuperado.

**Objetivo:** verificar se os documentos e segmentos mais úteis são priorizados no ranking.

**Componente avaliado:** recuperação.

### 4.4. Context Recall (Revocação do contexto)

Avalia se os contextos recuperados contêm as informações necessárias para responder à pergunta, considerando a resposta de referência.

**Objetivo:** identificar informações relevantes que deveriam ter sido recuperadas, mas não foram encontradas pelo sistema.

**Componente avaliado:** recuperação.

### 4.5. Interpretação das métricas

As métricas deverão ser representadas por valores normalizados, geralmente entre 0 e 1, sendo valores maiores indicativos de melhor desempenho na dimensão avaliada.

A interpretação deverá considerar:

- Faithfulness elevada: maior fundamentação das respostas nos contextos recuperados.
- Response Relevancy elevada: maior adequação das respostas às perguntas.
- Context Precision elevada: maior priorização de informações relevantes.
- Context Recall elevado: maior cobertura das informações necessárias.

As métricas deverão ser calculadas individualmente por caso e agregadas por estratégia experimental.

As quatro métricas deverão ser interpretadas conjuntamente, sem considerar uma única pontuação como representação suficiente da qualidade global do RAG.

### 4.6. Considerações sobre o avaliador

As métricas que utilizam avaliação baseada em LLM dependem de um modelo avaliador (*LLM as a Judge*).

O modelo avaliador deverá ser configurável e, preferencialmente, independente do modelo gerador.

Sua definição deverá considerar:

- Compatibilidade com RAGAS.
- Disponibilidade por API.
- Qualidade de avaliação.
- Limites de requisições.
- Estabilidade das respostas.
- Disponibilidade e custo de utilização.

O modelo avaliador, suas configurações e sua identificação deverão ser registrados em cada execução.

A escolha definitiva será realizada durante a implementação, após a definição dos modelos disponíveis para o projeto.

As avaliações automatizadas não substituirão a validação humana, especialmente na análise de respostas com baixa pontuação, inconsistências ou insuficiência de evidências.

## 5. Dataset de avaliação

### 5.1. Quantidade e organização

O conjunto de avaliação deverá conter pelo menos 20 casos principais válidos. O alvo inicial recomendado é de 25 casos. Além deles, deverá conter pelo menos cinco casos negativos complementares para avaliar a capacidade de abstenção.

Os casos principais deverão cobrir cinco categorias temáticas: conceitos fundamentais, desenvolvimento assistido por IA, Harness e agentes, arquitetura e RAG, e perguntas integradas. Deve-se buscar uma distribuição equilibrada entre as categorias, considerando a cobertura real do corpus, sem exigir o preenchimento artificial de cotas.

A cobertura deverá contemplar consultas conceituais, técnicas e perguntas que exijam a integração de informações provenientes de diferentes documentos.

### 5.2. Estrutura dos casos

Cada caso principal deverá possuir:

| Campo | Descrição |
|---|---|
| `id` | Identificador único do caso |
| `category` | Categoria da pergunta |
| `question` | Pergunta enviada ao DevIABot |
| `reference` | Resposta de referência elaborada manualmente |
| `reference_contexts` | Trechos que sustentam a resposta |
| `source_documents` | Identificação dos documentos de origem |
| `source_pages` | Páginas relacionadas às evidências |
| `expected_facts` | Informações essenciais esperadas |

As respostas e os contextos de referência deverão ser elaborados a partir dos documentos originais, mediante revisão humana. A validação automatizada verifica a estrutura do dataset e a existência dos documentos e intervalos de páginas citados; ela não comprova a qualidade semântica das perguntas, referências, contextos ou evidências. Essa revisão permanece sob responsabilidade humana.

O schema mantém `source_documents` e `source_pages` em listas separadas, sem associação explícita entre cada documento e suas páginas. A verificação automatizada pode confirmar que cada número de página existe em ao menos um dos documentos citados, mas não determina a qual documento a página pertence.

Os dados de referência não poderão ser derivados exclusivamente das respostas produzidas pelo próprio sistema avaliado.

### 5.3. Formato e armazenamento

O conjunto de avaliação será armazenado prioritariamente em JSON, permitindo integração com o pipeline Python e preservação dos metadados necessários à rastreabilidade.

Exemplo ilustrativo:

```json
{
  "id": "EV-001",
  "category": "harness",
  "question": "Qual é a função do AGENTS.md?",
  "reference": "O AGENTS.md estabelece as instruções e diretrizes que orientam o agente durante o desenvolvimento do projeto.",
  "reference_contexts": [
    "Trecho extraído do documento de referência..."
  ],
  "source_documents": [
    "material_harness.pdf"
  ],
  "source_pages": [12],
  "expected_facts": [
    "Define instruções para o agente",
    "Estabelece regras de desenvolvimento"
  ]
}
```

O exemplo representa somente a estrutura esperada. Os conteúdos definitivos dependerão dos documentos que comporão a base de conhecimento.

### 5.4. Compatibilidade com RAGAS

O dataset deverá ser compatível com a estrutura de avaliação do RAGAS, utilizando amostras de interação única (`SingleTurnSample`) e os campos exigidos pelas métricas selecionadas.

Os metadados específicos do DevIABot serão preservados separadamente e associados aos resultados por meio do identificador do caso.

Os dados utilizados nas métricas deverão contemplar, conforme as necessidades de cada métrica:

- Pergunta do usuário (`user_input`).
- Resposta gerada (`response`).
- Contextos recuperados (`retrieved_contexts`).
- Resposta de referência (`reference`).
- Contextos de referência (`reference_contexts`), quando exigidos pela implementação escolhida.

A implementação deverá utilizar as variantes de métricas compatíveis com os campos disponíveis e com a versão fixada do RAGAS.

### 5.5. Casos de avaliação negativa

Além dos casos principais, será criado um conjunto complementar de pelo menos cinco perguntas sem resposta disponível na base documental.

Esses casos deverão avaliar a capacidade do sistema de reconhecer a ausência de evidências suficientes, evitando respostas inventadas ou referências inexistentes.

Os casos negativos serão avaliados separadamente, por critérios de abstenção e inspeção humana.

Não serão incorporados indiscriminadamente ao cálculo das quatro métricas principais, pois não possuem necessariamente respostas de referência válidas.

## 6. Protocolo experimental

### 6.1. Preparação

Antes da execução dos experimentos, deverão ser realizadas as seguintes verificações:

1. Verificar a integridade dos documentos indexados.
2. Confirmar que a base vetorial e o índice BM25 correspondem à mesma versão do corpus.
3. Verificar a disponibilidade do modelo gerador e do modelo avaliador.
4. Validar o carregamento do dataset.
5. Verificar a configuração dos parâmetros de recuperação e geração.
6. Confirmar que o ambiente de avaliação está devidamente configurado.

Os experimentos somente poderão ser executados após a validação dessas condições.

### 6.2. Execução dos experimentos

Cada caso principal válido deverá ser executado nas três estratégias de recuperação.

Para cada execução:

1. Enviar a pergunta ao mecanismo de recuperação selecionado.
2. Recuperar os segmentos relevantes.
3. Registrar os rankings e as evidências retornadas.
4. Aplicar o limite de contexto estabelecido.
5. Encaminhar a pergunta e os contextos à LLM geradora.
6. Registrar a resposta produzida.
7. Calcular as quatro métricas utilizando o RAGAS.
8. Armazenar os resultados individuais e os dados de execução.

A avaliação deverá gerar resultados para os três experimentos, permitindo comparação por pergunta e por estratégia.

### 6.3. Controle de variáveis

Deverão permanecer constantes:

- Corpus documental.
- Versão dos documentos.
- Chunking e seus parâmetros.
- Perguntas e respostas de referência.
- Modelo gerador.
- Prompt de geração.
- Temperatura.
- Limite de tokens da resposta.
- Orçamento de contexto.
- Modelo avaliador.
- Configuração das métricas.

A única variável independente principal será a estratégia de recuperação.

A temperatura de geração deverá ser configurada preferencialmente em valor baixo, buscando reduzir variações entre respostas.

### 6.4. Repetibilidade

A avaliação deverá registrar as configurações e identificadores necessários para reproduzir os experimentos.

Sempre que possível, as execuções deverão utilizar os mesmos parâmetros e modelos.

Como serviços externos podem apresentar variações de resposta, indisponibilidade e alterações de infraestrutura, não deverá ser presumida determinística absoluta.

Uma repetição de execução poderá ser realizada para investigar instabilidade, variações relevantes ou resultados inconsistentes.

A comparação principal deverá utilizar uma execução completa e válida de cada estratégia, mantendo as repetições adicionais identificadas separadamente.

### 6.5. Avaliação dos casos negativos

Todos os casos negativos (mínimo de cinco) serão executados utilizando a estratégia híbrida como configuração principal.

Para cada caso, deverão ser registrados:

- Pergunta realizada.
- Contextos recuperados.
- Resposta produzida.
- Presença ou ausência de afirmações sem evidência.
- Reconhecimento explícito da insuficiência de informações.
- Avaliação humana do comportamento.

O objetivo será verificar se o DevIABot consegue reconhecer quando sua base documental não possui evidências suficientes para responder.

### 6.6. Tratamento de falhas

Falhas de API, limites de requisição, timeouts ou erros de avaliação deverão ser registrados.

Uma execução que apresente falha técnica não poderá ser contabilizada como pontuação zero de uma métrica.

Os resultados deverão distinguir:

- Avaliação concluída.
- Avaliação parcialmente concluída.
- Falha de geração.
- Falha de recuperação.
- Falha do modelo avaliador.
- Falha de comunicação com a API.

Execuções incompletas deverão ser identificadas no relatório e não poderão ser utilizadas como resultados completos na comparação principal.

## 7. Registro de resultados

### 7.1. Resultados individuais

Cada caso avaliado deverá preservar:

- Identificador da pergunta.
- Estratégia de recuperação.
- Documentos recuperados.
- Identificadores dos chunks.
- Páginas de origem.
- Ranking BM25.
- Ranking vetorial.
- Ranking híbrido, quando aplicável.
- Contextos efetivamente enviados à LLM.
- Resposta gerada.
- Pontuações das quatro métricas.
- Tempo de recuperação.
- Tempo de geração.
- Tempo de avaliação.
- Estado da execução.

Os rankings que não forem aplicáveis à estratégia utilizada deverão ser registrados como não aplicáveis.

### 7.2. Resultados agregados

Para cada estratégia experimental, deverão ser calculados:

- Média de Faithfulness.
- Média de Response Relevancy.
- Média de Context Precision.
- Média de Context Recall.
- Mediana das métricas.
- Desvio padrão, quando aplicável.
- Quantidade de avaliações concluídas.
- Quantidade de falhas.
- Tempo médio de recuperação.
- Tempo médio de geração.

Também deverá ser realizada uma comparação por pergunta, permitindo identificar em quais cenários cada estratégia apresentou melhores resultados.

### 7.3. Comparação entre estratégias

A análise deverá comparar:

- Desempenho geral de BM25.
- Desempenho geral da recuperação vetorial.
- Desempenho geral da recuperação híbrida.
- Diferenças entre as pontuações individuais.
- Categorias de perguntas com melhor desempenho.
- Categorias de perguntas com maior dificuldade.
- Impacto da estratégia de recuperação na qualidade das respostas.

A comparação deverá considerar que os resultados são pareados por pergunta, pois cada estratégia será avaliada sobre os mesmos casos.

Devido ao tamanho reduzido do dataset, os resultados serão interpretados como evidências exploratórias, sem generalizações estatísticas indevidas.

### 7.4. Rastreabilidade

Cada execução deverá possuir um identificador único e registrar:

- Data e horário.
- Versão do DevIABot.
- Versão do dataset.
- Identificação do corpus.
- Modelo gerador.
- Modelo avaliador.
- Versão do RAGAS.
- Parâmetros de recuperação.
- Parâmetros de geração.
- Configurações de avaliação.

Essas informações permitirão relacionar os resultados às condições em que foram produzidos.

## 8. Relatório HTML

### 8.1. Objetivo

Gerar automaticamente um relatório HTML consolidado, apresentando os resultados dos experimentos, a comparação entre as estratégias e a interpretação dos indicadores de qualidade.

O relatório deverá ser compreensível para usuários técnicos e acadêmicos.

### 8.2. Estrutura

O relatório deverá contemplar:

**1. Resumo executivo**

- Objetivo da avaliação.
- Descrição dos experimentos.
- Principais resultados.
- Conclusões gerais.

**2. Configuração experimental**

- Modelos utilizados.
- Versões das bibliotecas.
- Corpus e dataset.
- Parâmetros de recuperação e geração.

**3. Resultados gerais**

- Médias das quatro métricas.
- Comparação entre BM25, vetorial e híbrido.
- Gráficos comparativos.

**4. Análise individual**

- Resultados por pergunta.
- Categoria de cada caso.
- Respostas geradas.
- Pontuações individuais.

**5. Análise da recuperação**

- Chunks recuperados.
- Documentos e páginas de origem.
- Ranking BM25.
- Ranking vetorial.
- Resultado da fusão RRF.

**6. Desempenho operacional**

- Tempo de recuperação.
- Tempo de geração.
- Tempo de avaliação.
- Falhas e execuções incompletas.

**7. Casos negativos**

- Perguntas sem resposta disponível.
- Respostas produzidas.
- Avaliação da capacidade de abstenção.

**8. Diagnóstico**

- Problemas identificados.
- Possíveis causas.
- Oportunidades de melhoria.

**9. Conclusão**

- Interpretação dos resultados.
- Comparação das estratégias.
- Limitações experimentais.
- Recomendações para melhorias futuras.

### 8.3. Interpretação automática

O relatório deverá apresentar interpretações textuais dos resultados, relacionando as pontuações às dimensões avaliadas.

Exemplos:

- Baixa Faithfulness: possível produção de afirmações não sustentadas pelos contextos recuperados.
- Baixa Response Relevancy: respostas possivelmente inadequadas ou pouco relacionadas às perguntas.
- Baixa Context Precision: presença de informações irrelevantes em posições prioritárias.
- Baixa Context Recall: ausência de informações necessárias nos contextos recuperados.

As interpretações deverão ser apresentadas como hipóteses diagnósticas, e não como comprovação automática da causa do problema.

### 8.4. Formatos de saída

A avaliação deverá gerar:

- Relatório consolidado em HTML.
- Resultados individuais em JSON.
- Resultados tabulares em CSV.
- Metadados da execução em JSON ou YAML.

Os dados brutos deverão permitir reconstruir as tabelas e os gráficos do relatório sem a necessidade de executar novamente as chamadas aos modelos.

O relatório deverá ser produzido automaticamente ao final de uma avaliação concluída, inclusive quando existirem falhas parciais devidamente identificadas.

## 9. Critérios de aceite

A implementação do módulo de avaliação será considerada funcional quando atender aos seguintes critérios:

| ID | Critério | Condição de aprovação |
|---|---|---|
| EVA-01 | Dataset principal | Contém pelo menos 20 casos válidos e documentados. |
| EVA-02 | Referências | Todos os casos principais possuem respostas de referência revisadas. |
| EVA-03 | Categorias | Os casos estão organizados nas cinco categorias definidas. |
| EVA-04 | Recuperação lexical | O experimento BM25 é executado corretamente. |
| EVA-05 | Recuperação vetorial | O experimento ChromaDB é executado corretamente. |
| EVA-06 | Recuperação híbrida | O experimento BM25 + ChromaDB + RRF é executado corretamente. |
| EVA-07 | Métricas | As quatro métricas são calculadas para os casos válidos. |
| EVA-08 | Resultados individuais | As pontuações e evidências são armazenadas por pergunta e experimento. |
| EVA-09 | Comparabilidade | As três estratégias utilizam condições equivalentes de avaliação. |
| EVA-10 | Rastreabilidade | Documentos, páginas e chunks recuperados podem ser identificados. |
| EVA-11 | Desempenho | Os tempos de recuperação, geração e avaliação são registrados. |
| EVA-12 | Casos negativos | Os cinco cenários negativos são executáveis e possuem resultados registrados. |
| EVA-13 | Relatório HTML | O relatório consolidado é gerado automaticamente. |
| EVA-14 | Dados brutos | Resultados individuais são exportados em JSON e CSV. |
| EVA-15 | Reprodutibilidade | As configurações e versões utilizadas são registradas. |
| EVA-16 | Tratamento de falhas | Erros são registrados sem serem confundidos com pontuações válidas. |

### 9.1. Critérios quantitativos de qualidade

Os limites mínimos de qualidade para as quatro métricas serão definidos após a execução de uma primeira avaliação de referência (*baseline*).

A definição deverá considerar:

- Resultados observados.
- Distribuição das pontuações.
- Dificuldade das perguntas.
- Comportamento das estratégias.
- Capacidade do modelo avaliador.
- Inspeção humana de amostras.

Os limites deverão ser registrados e justificados antes da avaliação final.

A aprovação funcional do módulo de avaliação será independente do atingimento das metas quantitativas de qualidade do RAG.

Resultados abaixo das metas deverão ser apresentados como limitações ou oportunidades de melhoria, sem serem ocultados.

## 10. Reprodutibilidade e segurança

### 10.1. Reprodutibilidade

As execuções deverão ser reproduzíveis a partir do dataset, corpus e configurações registrados.

As versões das bibliotecas deverão ser fixadas no arquivo de dependências do projeto.

Os parâmetros de avaliação deverão ser centralizados em configuração, evitando valores dispersos no código.

### 10.2. Segurança

As chaves de API deverão ser armazenadas em variáveis de ambiente e nunca incluídas nos arquivos de resultados, relatórios ou no repositório GitHub.

Os registros de execução não deverão armazenar credenciais ou informações pessoais desnecessárias.

Os relatórios deverão apresentar apenas os dados necessários para explicar e reproduzir os experimentos.

### 10.3. Custos e limites de API

Como os experimentos utilizam modelos remotos, o módulo deverá:

- Registrar a quantidade de requisições.
- Tratar limites de utilização e indisponibilidade.
- Evitar reexecutar avaliações concluídas sem necessidade.
- Permitir reutilização dos resultados armazenados.
- Informar quando uma avaliação estiver incompleta.

A avaliação deverá permitir execução controlada, evitando chamadas desnecessárias aos modelos.

## 11. Limitações e considerações finais

A metodologia proposta apresenta algumas limitações:

- O conjunto mínimo de 20 casos e o alvo recomendado de 25 representam uma avaliação exploratória.
- As pontuações do RAGAS dependem da qualidade e consistência do modelo avaliador.
- A geração por modelos remotos pode apresentar variações entre execuções.
- Os resultados dependem da qualidade dos documentos e das respostas de referência.
- As métricas automatizadas não representam integralmente a qualidade percebida por usuários humanos.
- A comparação entre estratégias será válida principalmente para o corpus, os parâmetros e os modelos utilizados nos experimentos.

Os resultados não deverão ser interpretados como uma garantia de qualidade universal do sistema.

O módulo de avaliação deverá funcionar como instrumento de diagnóstico, comparação e melhoria contínua do RAG do DevIABot.

---

## Referências técnicas

- RAGAS. *Available Metrics*. Documentação oficial. https://docs.ragas.io/en/latest/concepts/metrics/available_metrics/
- RAGAS. *Evaluation Dataset*. Documentação oficial. https://docs.ragas.io/en/latest/concepts/components/eval_dataset/
- RAGAS. *Evaluation*. Documentação oficial. https://docs.ragas.io/en/latest/references/evaluate/

**Fim da especificação.**
