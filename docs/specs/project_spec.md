# project_spec.md

**Projeto:** DevIABot  
**Tipo:** Especificação funcional e técnica do projeto

---

# 1. Visão geral
a
## 1.1. Descrição

O DevIABot é um chatbot conversacional que utiliza Retrieval-Augmented Generation (RAG) para auxiliar estudantes, pesquisadores e profissionais no planejamento, estruturação e documentação de projetos de software e inteligência artificial.

A ferramenta combina uma base documental curada com modelos de linguagem para oferecer orientações técnicas contextualizadas, esclarecer dúvidas e conduzir o usuário por um processo progressivo de definição de projetos.

Além de responder a perguntas sobre desenvolvimento de software com IA, o DevIABot deverá conduzir o usuário desde a concepção inicial de uma ideia até a elaboração de um planejamento técnico estruturado. Ao final desse processo, deverá gerar um conjunto de documentos e instruções (Harness) que poderá ser utilizado por agentes externos de programação para implementar o projeto.

O DevIABot não será responsável pela implementação ou execução do código dos projetos planejados. Sua responsabilidade será compreender as necessidades do usuário, estruturar as decisões técnicas e produzir artefatos suficientemente claros e completos para orientar a implementação posterior.

## 1.2. Problema abordado

O desenvolvimento de projetos com auxílio de inteligência artificial exige mais do que a utilização de um modelo de linguagem para gerar código. É necessário compreender o problema, levantar requisitos, definir arquitetura, estabelecer tecnologias, documentar decisões e fornecer instruções consistentes aos agentes responsáveis pela implementação.

O DevIABot busca centralizar e orientar esse processo, combinando conhecimento técnico recuperado de fontes previamente selecionadas com uma experiência conversacional de planejamento.

## 1.3. Objetivo geral

Desenvolver um chatbot com arquitetura RAG capaz de fornecer orientações técnicas sobre desenvolvimento de projetos com IA e conduzir usuários na estruturação de projetos de software, gerando documentação e instruções organizadas para sua implementação por agentes externos.

## 1.4. Objetivos específicos

- Implementar uma base de conhecimento documental com ingestão e indexação controladas.
- Desenvolver um mecanismo RAG com recuperação híbrida de informações.
- Integrar modelos de linguagem para geração de respostas contextualizadas.
- Implementar uma interface conversacional.
- Desenvolver um fluxo guiado de planejamento de projetos.
- Gerar documentos técnicos e um Harness a partir das informações levantadas durante o planejamento.
- Permitir revisão e aprovação dos artefatos gerados pelo usuário.
- Implementar mecanismos de avaliação para analisar a qualidade da recuperação e das respostas produzidas pelo RAG.
- Registrar evidências que permitam rastrear as fontes utilizadas nas respostas.

# 2. Público-alvo e personas

## 2.1. Público-alvo principal

Estudantes e pesquisadores que desejam transformar ideias em projetos de software ou inteligência artificial, mas precisam de orientação para definir requisitos, arquitetura, tecnologias e documentação técnica.

## 2.2. Público-alvo secundário

Desenvolvedores e profissionais de tecnologia interessados em consultar materiais técnicos e estruturar projetos com auxílio de inteligência artificial.

## 2.3. Necessidades dos usuários

- Obter respostas técnicas fundamentadas em materiais de referência.
- Compreender conceitos e práticas relacionados ao desenvolvimento com IA.
- Organizar ideias ainda pouco definidas.
- Identificar requisitos e restrições de um projeto.
- Receber orientação para decisões arquiteturais e tecnológicas.
- Produzir documentação técnica consistente.
- Preparar instruções para agentes externos de programação.

# 3. Escopo funcional

O DevIABot será organizado em duas funcionalidades principais e complementares.

## 3.1. Consultoria técnica com RAG

O usuário poderá realizar perguntas sobre desenvolvimento de software e inteligência artificial.

O sistema deverá:

1. Receber a pergunta.
2. Interpretar a intenção e o contexto da conversa.
3. Recuperar informações relevantes na base documental.
4. Combinar resultados de recuperação semântica e lexical.
5. Utilizar as informações recuperadas como contexto para a geração.
6. Produzir uma resposta coerente, contextualizada e fundamentada.
7. Apresentar referências aos documentos utilizados, quando aplicável.

Essa funcionalidade deverá permitir perguntas técnicas pontuais e conversas com múltiplas interações.

## 3.2. Planejamento e estruturação de projetos

O DevIABot deverá oferecer um fluxo conversacional guiado para transformar uma ideia inicial em um projeto tecnicamente estruturado.

O processo deverá contemplar:

1. **Descoberta da ideia:** compreender o problema, a motivação e os objetivos do usuário.
2. **Levantamento de requisitos:** identificar funcionalidades, usuários, restrições e requisitos não funcionais.
3. **Definição do escopo:** delimitar o que será desenvolvido e o que ficará fora do projeto.
4. **Planejamento técnico:** propor arquitetura, componentes, tecnologias e integrações.
5. **Estruturação da implementação:** organizar funcionalidades, etapas, prioridades e critérios de aceitação.
6. **Geração documental:** produzir os documentos técnicos necessários para orientar a implementação.
7. **Geração do Harness:** consolidar instruções, especificações e regras que poderão ser utilizadas por um agente externo de programação.
8. **Revisão:** permitir que o usuário analise os documentos, solicite alterações e aprove as versões finais.

O planejamento deverá ser progressivo. O sistema não deverá exigir que o usuário forneça todas as informações de uma só vez, mas deverá identificar lacunas e formular perguntas conforme a necessidade.

## 3.3. Geração de documentos e Harness

A partir do planejamento aprovado, o DevIABot deverá gerar um conjunto organizado de artefatos.

Os documentos poderão incluir:

- Especificação geral do projeto.
- Especificações técnicas de componentes.
- Requisitos funcionais e não funcionais.
- Critérios de aceitação.
- Arquitetura e estrutura de diretórios.
- Instruções gerais para o agente de programação (`AGENTS.md`).
- Prompt inicial para orientar a execução do projeto (`BOOTSTRAP_PROMPT.md`).
- Persona ou diretrizes de comportamento do agente, quando necessário.
- Configurações e Skills específicas do projeto, quando aplicáveis.
- README e demais documentos de apoio, conforme o escopo definido.

A composição do Harness deverá ser adaptável à complexidade e às necessidades de cada projeto. Nem todo projeto precisará de todos os artefatos possíveis.

Os documentos deverão ser consistentes entre si e utilizar as informações levantadas durante o planejamento como fonte principal.

O usuário deverá poder revisar os documentos gerados e solicitar modificações antes de considerá-los concluídos.

**Limite de responsabilidade:** o DevIABot gera o planejamento e os artefatos de orientação. A implementação, execução e validação do software planejado ficam sob responsabilidade do usuário e dos agentes externos que ele escolher utilizar.

# 4. Fora do escopo da primeira versão

Para manter a implementação viável e concentrada nas funcionalidades centrais, a primeira versão não contemplará:

- Implementação automática dos projetos planejados.
- Execução autônoma de agentes de programação.
- Controle direto de VS Code ou de outros ambientes de desenvolvimento.
- Edição automática de repositórios externos.
- Deploy ou publicação automática de aplicações.
- Treinamento ou fine-tuning de modelos de linguagem.
- Pesquisa automática e ingestão indiscriminada de documentos da internet.
- Ingestão automática de arquivos enviados durante conversas comuns.
- Autenticação e gerenciamento de múltiplos usuários.
- Persistência completa de projetos e conversas em banco de dados.
- Colaboração simultânea entre usuários.

A arquitetura deverá, entretanto, evitar decisões que impeçam a incorporação futura dessas funcionalidades.

# 5. Fluxos de utilização

## 5.1. Consulta técnica

1. O usuário acessa a interface.
2. Inicia uma conversa ou continua uma conversa existente na sessão.
3. Envia uma pergunta técnica.
4. O sistema interpreta a solicitação.
5. O mecanismo RAG recupera os trechos mais relevantes.
6. O modelo de linguagem recebe a pergunta e o contexto recuperado.
7. A resposta é apresentada ao usuário.
8. Quando possível, são apresentadas referências às fontes utilizadas.

## 5.2. Planejamento de projeto

1. O usuário inicia um novo planejamento.
2. O chatbot solicita uma descrição inicial da ideia.
3. O sistema conduz o levantamento de informações por meio de perguntas progressivas.
4. As informações são organizadas em uma estrutura de planejamento.
5. O sistema identifica informações ausentes, inconsistências e decisões que precisam ser esclarecidas.
6. O usuário recebe propostas de arquitetura, tecnologias e organização do projeto.
7. As decisões são revisadas e consolidadas.
8. O sistema gera os documentos e o Harness.
9. O usuário revisa os artefatos e solicita ajustes.
10. Os documentos aprovados ficam disponíveis para exportação.

O RAG poderá ser utilizado durante o planejamento para fundamentar recomendações técnicas. Entretanto, o planejamento não deverá depender exclusivamente da recuperação documental: o modelo também deverá organizar informações fornecidas pelo usuário e aplicar raciocínio sobre os requisitos levantados.

## 5.3. Revisão de documentos

1. O sistema apresenta os artefatos gerados.
2. O usuário seleciona um documento para revisão.
3. O usuário solicita alterações ou esclarecimentos.
4. O sistema atualiza o documento considerando as decisões já estabelecidas.
5. O documento revisado é apresentado integralmente.
6. O usuário aprova ou solicita novas alterações.

# 6. Arquitetura geral

## 6.1. Visão arquitetural

A aplicação será organizada em módulos independentes, com separação entre interface, orquestração, recuperação documental, geração, planejamento, Harness e avaliação.

A arquitetura deverá permitir que cada componente seja desenvolvido, testado e substituído com o mínimo de impacto sobre os demais.

## 6.2. Componentes principais

### Interface

Responsável pela interação com o usuário, incluindo:

- Chat conversacional.
- Histórico de mensagens da sessão.
- Inicialização de planejamentos.
- Apresentação dos documentos gerados.
- Revisão e aprovação dos artefatos.
- Exportação dos resultados.

### Orquestração

Responsável por interpretar as solicitações e direcioná-las aos módulos adequados.

Deverá distinguir, no mínimo:

- Consultas técnicas.
- Etapas de planejamento.
- Solicitações de geração documental.
- Revisões e alterações de artefatos.

Também deverá preservar o contexto necessário para a continuidade da conversa e do planejamento.

### Ingestão documental

Responsável por processar os documentos previamente selecionados para a base de conhecimento.

Etapas:

1. Leitura dos arquivos.
2. Extração do conteúdo.
3. Limpeza e normalização.
4. Segmentação em chunks.
5. Geração de metadados.
6. Geração de embeddings.
7. Indexação nos mecanismos de recuperação.

A ingestão será controlada pelos responsáveis pelo projeto.

### Recuperação híbrida

Responsável por recuperar trechos relevantes a partir de uma consulta.

Deverá combinar:

- Recuperação vetorial, baseada em similaridade semântica.
- Recuperação lexical, baseada em correspondência textual.
- Fusão dos resultados por Reciprocal Rank Fusion (RRF).

Os resultados serão organizados e encaminhados à geração.

### Geração

Responsável pela comunicação com o modelo de linguagem e pela produção das respostas.

Deverá receber:

- Instruções de sistema.
- Pergunta do usuário.
- Contexto conversacional relevante.
- Contexto documental recuperado, quando aplicável.
- Instruções específicas da funcionalidade acionada.

A geração deverá ser desacoplada do provedor de modelo, permitindo alterações futuras.

### Planejamento de projetos

Responsável por conduzir o fluxo de descoberta, levantamento de requisitos e estruturação técnica.

Deverá manter as informações do projeto organizadas em uma representação estruturada, evitando depender exclusivamente do histórico textual da conversa.

### Geração de Harness

Responsável por transformar o planejamento consolidado em documentos e instruções.

Deverá:

- Utilizar os dados estruturados do planejamento.
- Aplicar modelos de documentos apropriados.
- Manter consistência entre os artefatos.
- Permitir geração e atualização individual dos documentos.
- Disponibilizar os arquivos para exportação.

### Avaliação

Responsável por executar experimentos e analisar o desempenho do RAG.

Deverá permitir a execução de avaliações com diferentes estratégias de recuperação, calcular métricas e gerar relatórios.

A avaliação deverá utilizar um conjunto de dados próprio, separado da base documental de consulta.

## 6.3. Diagrama conceitual

```text
                         USUÁRIO
                            |
                            v
                    INTERFACE STREAMLIT
                            |
                            v
                      ORQUESTRADOR
                            |
              +-------------+-------------+
              |                           |
              v                           v
        CONSULTA TÉCNICA             PLANEJAMENTO
              |                           |
              v                           v
        RECUPERAÇÃO RAG          DADOS E REQUISITOS
              |                           |
              v                           v
        GERAÇÃO COM LLM          PLANEJAMENTO TÉCNICO
              |                           |
              |                           v
              |                     GERAÇÃO HARNESS
              |                           |
              v                           v
          RESPOSTA                  DOCUMENTOS
              |                           |
              +-------------+-------------+
                            |
                            v
                          USUÁRIO


     BASE DOCUMENTAL                  AVALIAÇÃO
            |                             |
            v                             v
        INGESTÃO                  evaluation_dataset.json
            |                             |
            v                             v
      INDEXAÇÃO RAG               EXPERIMENTOS RAG
            |                             |
            v                             v
      BM25 + VETORES               MÉTRICAS E RELATÓRIOS
            |
            v
       RECUPERAÇÃO
```

O diagrama representa os principais fluxos conceituais. A implementação deverá permitir que o planejamento utilize a recuperação RAG quando houver necessidade de fundamentação técnica, sem tornar toda interação dependente dela.

# 7. Base de conhecimento e avaliação

## 7.1. Base documental do RAG

A base de conhecimento será composta por documentos previamente selecionados, relevantes para o domínio do projeto.

Exemplos de materiais:

- Documentações técnicas.
- Materiais didáticos.
- Artigos científicos.
- Guias de desenvolvimento.
- Referências sobre engenharia de software e inteligência artificial.

A ingestão será controlada e realizada previamente, não durante as conversas dos usuários.

Os documentos deverão possuir metadados que permitam identificar sua origem e, quando possível, página, seção e outras informações relevantes.

## 7.2. Conjunto de avaliação

O projeto deverá possuir um conjunto de dados específico para avaliação do RAG:

`data/evaluation/evaluation_dataset.json`

Esse arquivo será independente da base documental indexada.

Sua finalidade será armazenar casos de teste estruturados, incluindo perguntas, referências esperadas e informações necessárias para avaliar os resultados do sistema.

O conjunto será utilizado para comparar diferentes estratégias de recuperação e analisar a qualidade das respostas.

A estrutura definitiva dos casos, os critérios de avaliação, as métricas e os protocolos experimentais serão definidos em `docs/specs/spec_evaluation.md`.

A aplicação deverá permitir que os experimentos utilizem esse conjunto de dados de maneira reproduzível.

# 8. Requisitos funcionais

| ID | Requisito |
|---|---|
| RF-01 | O sistema deve disponibilizar uma interface conversacional. |
| RF-02 | O usuário deve poder enviar perguntas e receber respostas do chatbot. |
| RF-03 | O sistema deve manter o contexto conversacional durante a sessão. |
| RF-04 | O sistema deve consultar a base documental previamente indexada. |
| RF-05 | O sistema deve implementar recuperação vetorial. |
| RF-06 | O sistema deve implementar recuperação lexical utilizando BM25. |
| RF-07 | O sistema deve combinar os resultados por RRF. |
| RF-08 | O sistema deve utilizar o contexto recuperado na geração de respostas técnicas. |
| RF-09 | O sistema deve apresentar referências documentais quando aplicável. |
| RF-10 | O sistema deve permitir iniciar um novo planejamento de projeto. |
| RF-11 | O chatbot deve conduzir o levantamento de requisitos por perguntas progressivas. |
| RF-12 | O sistema deve organizar as informações levantadas em uma estrutura de dados do projeto. |
| RF-13 | O sistema deve identificar informações ausentes e inconsistências relevantes no planejamento. |
| RF-14 | O sistema deve auxiliar na definição de arquitetura e tecnologias. |
| RF-15 | O sistema deve estruturar o escopo e as etapas de implementação. |
| RF-16 | O sistema deve permitir revisar e consolidar as decisões do planejamento. |
| RF-17 | O sistema deve gerar documentos técnicos a partir do planejamento consolidado. |
| RF-18 | O sistema deve gerar um conjunto de artefatos Harness adequado ao projeto. |
| RF-19 | O sistema deve permitir revisar e atualizar documentos individualmente. |
| RF-20 | O sistema deve disponibilizar os documentos gerados para exportação. |
| RF-21 | O sistema deve utilizar uma persona e instruções de comportamento consistentes. |
| RF-22 | O sistema deve permitir executar avaliações do RAG utilizando o conjunto de dados de avaliação. |
| RF-23 | O sistema deve permitir comparar estratégias de recuperação. |
| RF-24 | O sistema deve calcular as métricas de avaliação definidas na especificação de avaliação. |
| RF-25 | O sistema deve gerar relatórios dos experimentos. |

# 9. Requisitos não funcionais

## 9.1. Usabilidade

- A interface deverá ser simples e intuitiva.
- O fluxo de planejamento deverá ser progressivo.
- As perguntas deverão ser contextualizadas e evitar solicitações redundantes.
- Os documentos deverão ser apresentados de maneira organizada e legível.

## 9.2. Manutenibilidade

- O código deverá ser modular.
- Os componentes deverão possuir responsabilidades bem definidas.
- Configurações deverão ser centralizadas.
- A comunicação com provedores externos deverá ser abstraída.
- A arquitetura deverá permitir evolução futura sem reestruturação completa.

## 9.3. Confiabilidade

- O sistema deverá tratar falhas de comunicação com APIs.
- O sistema deverá tratar erros de leitura e processamento de documentos.
- Respostas técnicas deverão distinguir informações recuperadas de inferências do modelo.
- O sistema deverá evitar apresentar informações sem sustentação como se fossem fatos documentados.

## 9.4. Desempenho

- A recuperação documental deverá evitar processamento desnecessário da base completa a cada consulta.
- O tamanho do contexto enviado ao modelo deverá respeitar os limites do modelo selecionado.
- O sistema deverá registrar tempos relevantes de processamento para permitir análise de desempenho.

## 9.5. Segurança e privacidade

- Chaves de API deverão ser armazenadas em variáveis de ambiente.
- Arquivos `.env` não deverão ser versionados.
- O sistema deverá evitar exposição de credenciais em logs.
- Os dados das conversas deverão permanecer restritos à sessão local na primeira versão.
- Os documentos enviados aos provedores externos deverão se limitar ao contexto necessário para a geração.

## 9.6. Compatibilidade

- O projeto deverá ser desenvolvido em Python 3.12.
- A aplicação deverá funcionar localmente em ambiente compatível com Streamlit.
- As dependências deverão estar documentadas e versionadas.

# 10. Tecnologias e ferramentas

| Tecnologia | Responsabilidade |
|---|---|
| Python 3.12 | Linguagem principal |
| Streamlit | Interface web local |
| OpenRouter | Acesso a modelos de linguagem e, se compatível, embeddings |
| PyMuPDF | Extração de conteúdo de PDFs |
| tiktoken | Apoio à tokenização e segmentação, conforme compatibilidade com o modelo selecionado |
| ChromaDB | Armazenamento e recuperação vetorial |
| BM25 | Recuperação lexical |
| Reciprocal Rank Fusion | Combinação dos resultados de recuperação |
| RAGAS | Avaliação da qualidade do RAG |
| pytest | Testes automatizados |
| YAML | Configurações da aplicação |
| Git e GitHub | Versionamento e repositório |

A escolha definitiva dos modelos de linguagem e embeddings deverá considerar disponibilidade, custo, limites de utilização, compatibilidade técnica e qualidade dos resultados.

A utilização do OpenRouter para embeddings dependerá da disponibilidade de modelos e endpoints adequados. Caso não seja viável, deverá ser considerado um provedor alternativo para essa finalidade.

A ferramenta de tokenização deverá ser compatível, sempre que possível, com o modelo utilizado na etapa correspondente. A escolha definitiva será detalhada na especificação técnica do RAG.

# 11. Configuração e gerenciamento de estado

## 11.1. Configurações

As configurações gerais deverão ser centralizadas em:

`config/settings.yaml`

O arquivo poderá conter:

- Parâmetros de recuperação.
- Configurações de chunking.
- Quantidade de resultados recuperados.
- Parâmetros de geração.
- Configurações de avaliação.
- Caminhos dos diretórios.
- Identificadores dos modelos utilizados.

Credenciais e chaves de API deverão ser obtidas exclusivamente por variáveis de ambiente.

## 11.2. Estado da aplicação

Na primeira versão, o gerenciamento de conversas e planejamentos será realizado utilizando o estado de sessão do Streamlit.

Não será implementado banco de dados para persistência de usuários, conversas ou projetos.

Entretanto, os dados de planejamento deverão ser organizados em estruturas independentes da interface, permitindo que uma camada futura de persistência seja adicionada sem alterar substancialmente as regras de negócio.

A arquitetura deverá separar:

- Estado da interface.
- Dados estruturados dos projetos.
- Histórico conversacional.
- Documentos gerados.

# 12. Tratamento de erros

O sistema deverá tratar adequadamente:

- Falhas de comunicação com o provedor de modelos.
- Ausência ou invalidez de chaves de API.
- Respostas vazias ou inválidas dos modelos.
- Erros na extração de PDFs.
- Documentos sem conteúdo utilizável.
- Falhas na geração de embeddings.
- Erros de indexação.
- Falhas na recuperação documental.
- Problemas na geração ou exportação de arquivos.
- Dados incompletos ou inconsistentes durante o planejamento.

As mensagens de erro apresentadas ao usuário deverão ser compreensíveis, sem expor detalhes internos ou informações sensíveis.

# 13. Estrutura inicial do projeto

A estrutura proposta deverá orientar a implementação, podendo ser ajustada pelo agente de programação desde que as responsabilidades e a separação modular sejam preservadas.

```text
DevIABot/
│
├── AGENTS.md
├── BOOTSTRAP_PROMPT.md
├── ACCEPTANCE_CRITERIA.md
├── persona.md
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── manifest.yaml
│
├── config/
│   └── settings.yaml
│
├── docs/
│   ├── specs/
│   │   ├── project_spec.md
│   │   ├── rag_spec.md
│   │   └── spec_evaluation.md
│   │
│   └── evaluation/
│       └── README.md
│
├── skills/
│   ├── environment-security/
│   ├── pdf-ingestion-indexing/
│   ├── hybrid-retrieval-generation/
│   ├── project-planning-harness/
│   ├── evaluation-reports/
│   └── documentation/
│
├── src/
│   └── deviabot/
│       ├── __init__.py
│       ├── app.py
│       │
│       ├── core/
│       │   ├── config.py
│       │   ├── exceptions.py
│       │   └── logging.py
│       │
│       ├── ingestion/
│       │   ├── pdf.py
│       │   ├── chunking.py
│       │   └── indexing.py
│       │
│       ├── retrieval/
│       │   ├── vector.py
│       │   ├── lexical.py
│       │   └── hybrid.py
│       │
│       ├── generation/
│       │   └── llm.py
│       │
│       ├── orchestration/
│       │   ├── chat.py
│       │   └── project_planner.py
│       │
│       ├── harness/
│       │   ├── generator.py
│       │   └── exporter.py
│       │
│       ├── evaluation/
│       │   ├── evaluator.py
│       │   ├── metrics.py
│       │   └── reports.py
│       │
│       └── ui/
│           ├── chat.py
│           ├── planning.py
│           └── components.py
│
├── data/
│   ├── documents/
│   ├── chroma/
│   └── evaluation/
│       └── evaluation_dataset.json
│
├── reports/
│
└── tests/
    ├── test_ingestion.py
    ├── test_chunking.py
    ├── test_retrieval.py
    ├── test_generation.py
    ├── test_planning.py
    └── test_evaluation.py
```

# 14. Testes e validação

A implementação deverá contemplar testes automatizados e validações funcionais.

## 14.1. Testes unitários

Deverão ser testados, no mínimo:

- Extração de conteúdo de PDFs.
- Segmentação de documentos.
- Geração e armazenamento de embeddings.
- Recuperação vetorial.
- Recuperação lexical.
- Fusão dos resultados.
- Comunicação com o modelo de linguagem.
- Organização dos dados de planejamento.
- Geração de documentos.
- Exportação dos artefatos.
- Cálculo das métricas de avaliação.

## 14.2. Testes de integração

Deverão validar a interação entre:

- Ingestão e indexação.
- Recuperação e geração.
- Orquestração e planejamento.
- Planejamento e geração do Harness.
- Avaliação e geração de relatórios.

## 14.3. Testes funcionais

Deverão verificar os principais fluxos de utilização:

- Realizar uma consulta técnica.
- Receber uma resposta com contexto recuperado.
- Iniciar e concluir um planejamento.
- Gerar documentos técnicos.
- Revisar documentos.
- Exportar o Harness.
- Executar uma avaliação do RAG.

# 15. Critérios gerais de aceitação

A primeira versão será considerada funcionalmente concluída quando:

| ID | Critério |
|---|---|
| PA-01 | A aplicação iniciar localmente sem erros críticos. |
| PA-02 | A interface conversacional permitir enviar e receber mensagens. |
| PA-03 | O sistema preservar o contexto da conversa durante a sessão. |
| PA-04 | A ingestão de documentos PDF funcionar adequadamente. |
| PA-05 | Os documentos processados forem indexados corretamente. |
| PA-06 | A recuperação vetorial funcionar. |
| PA-07 | A recuperação lexical funcionar. |
| PA-08 | A recuperação híbrida combinar os resultados por RRF. |
| PA-09 | O modelo gerar respostas utilizando o contexto recuperado. |
| PA-10 | As respostas apresentarem referências às fontes quando aplicável. |
| PA-11 | O fluxo de planejamento conduzir o usuário pelo levantamento de requisitos. |
| PA-12 | As informações do projeto forem organizadas em estrutura de dados própria. |
| PA-13 | O sistema auxiliar na definição de arquitetura e tecnologias. |
| PA-14 | O sistema gerar documentos técnicos a partir do planejamento. |
| PA-15 | O sistema gerar um Harness coerente com o projeto planejado. |
| PA-16 | O usuário conseguir revisar e atualizar os documentos. |
| PA-17 | Os artefatos puderem ser exportados. |
| PA-18 | O sistema executar os experimentos de avaliação definidos. |
| PA-19 | As métricas previstas na especificação de avaliação forem calculadas. |
| PA-20 | Os relatórios de avaliação forem gerados nos formatos definidos. |
| PA-21 | As principais funcionalidades possuírem testes automatizados. |
| PA-22 | O projeto possuir documentação de instalação, configuração e utilização. |

Os critérios detalhados e os procedimentos de verificação deverão ser mantidos em `ACCEPTANCE_CRITERIA.md` e nas especificações técnicas correspondentes.

# 16. Ética, transparência e responsabilidade

O DevIABot deverá:

- Evitar apresentar respostas geradas como informações necessariamente corretas.
- Indicar fontes documentais utilizadas quando aplicável.
- Diferenciar informações recuperadas de sugestões e inferências.
- Sinalizar incertezas e lacunas relevantes.
- Evitar inventar referências ou atribuir informações a documentos que não as sustentam.
- Informar limitações técnicas quando não houver contexto suficiente.
- Permitir que o usuário revise as decisões e os documentos gerados.

O planejamento e os artefatos produzidos deverão ser tratados como recomendações e documentos de apoio, cabendo ao usuário avaliar sua adequação antes de utilizá-los.

# 17. Reprodutibilidade e entrega

O projeto deverá ser mantido em repositório Git, com histórico de alterações e documentação suficiente para permitir sua reprodução.

A entrega deverá contemplar:

- Código-fonte.
- `README.md`.
- `requirements.txt`.
- `.env.example`.
- `.gitignore`.
- `manifest.yaml`.
- Documentação técnica.
- Especificações do projeto.
- Harness de desenvolvimento.
- Testes automatizados.
- Conjunto de avaliação.
- Relatórios dos experimentos.

As instruções de instalação, configuração e execução deverão estar documentadas no README.

A estrutura também deverá permitir identificar as versões das dependências, configurações e modelos utilizados nos experimentos.

# 18. Documentos relacionados

Esta especificação deverá ser utilizada como referência central para o desenvolvimento do DevIABot.

Os documentos complementares serão:

| Documento | Responsabilidade |
|---|---|
| `AGENTS.md` | Definir as regras gerais para o agente responsável pela implementação do DevIABot. |
| `BOOTSTRAP_PROMPT.md` | Orientar a sequência de execução e implementação do projeto. |
| `ACCEPTANCE_CRITERIA.md` | Descrever os critérios detalhados e verificáveis de aceitação. |
| `persona.md` | Definir a identidade, o comportamento e as diretrizes do chatbot. |
| `docs/specs/rag_spec.md` | Especificar tecnicamente a arquitetura e o funcionamento do RAG. |
| `docs/specs/spec_evaluation.md` | Definir metodologia, métricas e experimentos de avaliação. |
| `config/settings.yaml` | Centralizar as configurações da aplicação. |
| `manifest.yaml` | Descrever os componentes e artefatos do projeto conforme os requisitos de entrega. |

---

**Fim da especificação.**